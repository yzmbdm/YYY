"""LangGraph 智能预约 Agent。

流程：意图识别 → RAG 检索 → Tool Calling → 预约节点（查空闲 / 确认 / 提交）→ 组织回答。
每一步都会写入 steps，供 SSE 推送给前端做「过程可见」。
"""
import json
import re
from datetime import date, datetime, timedelta
from typing import Optional, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from ..database import SessionLocal
from ..models import Lab
from .llm import get_llm
from .rag import build_context
from .tools import (
    ALL_TOOLS,
    check_lab_availability_tool,
    create_booking_tool,
    list_equipments_tool,
    list_labs_tool,
    my_bookings_tool,
)


class AgentState(TypedDict, total=False):
    messages: list
    user_id: int
    question: str
    intent: str
    slots: dict
    rag_context: str
    tool_context: str
    booking_result: dict
    need_confirm: bool
    steps: list
    answer_hint: str
    answer_messages: list


def _step(state: AgentState, node: str, detail: str) -> list:
    steps = list(state.get("steps", []))
    steps.append({"node": node, "detail": detail, "time": datetime.now().strftime("%H:%M:%S")})
    return steps


def _date_from_text(text: str) -> Optional[str]:
    today = date.today()
    if "今天" in text:
        return today.isoformat()
    if "明天" in text:
        return (today + timedelta(days=1)).isoformat()
    if "后天" in text:
        return (today + timedelta(days=2)).isoformat()
    m = re.search(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None
    m = re.search(r"(\d{1,2})月(\d{1,2})日", text)
    if m:
        try:
            d = date(today.year, int(m.group(1)), int(m.group(2)))
            return d.isoformat() if d >= today else d.replace(year=today.year + 1).isoformat()
        except ValueError:
            return None
    return None


def _slots_from_text(text: str) -> dict:
    slots: dict = {}
    db = SessionLocal()
    try:
        for lab in db.query(Lab).filter(Lab.status == 1).all():
            if lab.name in text or lab.code.lower() in text.lower():
                slots["lab_id"] = lab.id
                slots["lab_name"] = lab.name
                break
    finally:
        db.close()
    d = _date_from_text(text)
    if d:
        slots["date"] = d
    m = re.search(r"(\d{1,2}:\d{2})\s*[-~—到至]\s*(\d{1,2}:\d{2})", text)
    if m:
        slots["start_time"] = f"{int(m.group(1).split(':')[0]):02d}:{m.group(1).split(':')[1]}"
        slots["end_time"] = f"{int(m.group(2).split(':')[0]):02d}:{m.group(2).split(':')[1]}"
    else:
        m2 = re.search(r"(\d{1,2})\s*点\s*到\s*(\d{1,2})\s*点", text)
        if m2:
            slots["start_time"] = f"{int(m2.group(1)):02d}:00"
            slots["end_time"] = f"{int(m2.group(2)):02d}:00"
    return slots


def perceive(state: AgentState) -> dict:
    question = state["question"]
    full_text = " ".join(m.content for m in state["messages"] if isinstance(m, HumanMessage))
    confirm = bool(re.search(r"确认|确定|是的|提交|就这个|没问题|可以", question))
    booking_words = re.search(r"预约|预订|订实验室|申请使用|帮我约", full_text)
    if confirm and ("确认预约" in question or "提交预约" in question):
        intent = "booking"
    elif booking_words and not re.search(r"规则|怎么取消|如何取消|取消预约|几点开放", question):
        intent = "booking"
    elif re.search(r"规则|开放|几点|怎么|如何|能不能|取消|规范|设备|实验室", question):
        intent = "query"
    else:
        intent = "chat"
    slots = _slots_from_text(full_text)
    detail = f"识别意图：{intent}" + (f"，已提取槽位 {slots}" if slots else "")
    return {"intent": intent, "slots": slots, "steps": _step(state, "意图识别", detail)}


def retrieve(state: AgentState) -> dict:
    context, hits = build_context(state["question"], k=3)
    detail = f"命中 {len(hits)} 条知识片段" + (f"（{hits[0]['source']}）" if hits else "")
    return {
        "rag_context": context,
        "steps": _step(state, "RAG 知识库检索", detail),
    }


def tools(state: AgentState) -> dict:
    """Tool Calling：预约意图只查空闲；查询意图由模型决定调用哪些工具。"""
    question = state["question"]
    context_parts: list[str] = []
    steps = list(state.get("steps", []))

    if state["intent"] == "booking":
        slots = state.get("slots", {})
        if not slots.get("lab_id"):
            result = json.loads(list_labs_tool.invoke({"keyword": ""}))
            context_parts.append("可选实验室：" + json.dumps(result, ensure_ascii=False))
            steps.append({"node": "Tool Calling", "detail": "调用 list_labs_tool 查询可选实验室",
                          "time": datetime.now().strftime("%H:%M:%S")})
        elif slots.get("date") and slots.get("start_time") and slots.get("end_time"):
            result = json.loads(check_lab_availability_tool.invoke({
                "lab_id": slots["lab_id"], "booking_date": slots["date"],
                "start_time": slots["start_time"], "end_time": slots["end_time"],
            }))
            context_parts.append("时段检查结果：" + json.dumps(result, ensure_ascii=False))
            steps.append({"node": "Tool Calling", "detail": "调用 check_lab_availability_tool 检查时段冲突",
                          "time": datetime.now().strftime("%H:%M:%S")})
        else:
            result = json.loads(list_labs_tool.invoke({"keyword": ""}))
            context_parts.append("实验室信息：" + json.dumps(result, ensure_ascii=False))
            steps.append({"node": "Tool Calling", "detail": "调用 list_labs_tool 获取开放时间",
                          "time": datetime.now().strftime("%H:%M:%S")})
    else:
        called = False
        llm = get_llm(0.0).bind_tools(ALL_TOOLS)
        try:
            decision = llm.invoke([
                SystemMessage(content=(
                    "你是工具调度器。根据用户问题从给定工具中选择并调用必要的工具；"
                    "若问题只涉及规则且知识库足够回答，则不调用工具。"
                )),
                HumanMessage(content=question),
            ])
            tool_calls = getattr(decision, "tool_calls", None) or []
        except Exception:
            tool_calls = []
        tool_map = {t.name: t for t in ALL_TOOLS}
        for call in tool_calls:
            fn = tool_map.get(call.get("name"))
            if not fn:
                continue
            called = True
            try:
                result = fn.invoke(call.get("args", {}))
            except Exception as exc:
                result = json.dumps({"error": str(exc)}, ensure_ascii=False)
            context_parts.append(f"{call['name']} 返回：{result}")
            steps.append({"node": "Tool Calling", "detail": f"调用 {call['name']}",
                          "time": datetime.now().strftime("%H:%M:%S")})
        if not called:
            # 本地模型无 tool_calls 能力时的确定性兜底
            if "设备" in question:
                result = list_equipments_tool.invoke({"keyword": ""})
                label = "list_equipments_tool"
            elif "我的预约" in question or "我的预定" in question:
                result = my_bookings_tool.invoke({"user_id": state["user_id"]})
                label = "my_bookings_tool"
            elif "实验室" in question or "有哪些" in question:
                result = list_labs_tool.invoke({"keyword": ""})
                label = "list_labs_tool"
            else:
                result = ""
                label = ""
            if label:
                context_parts.append(f"{label} 返回：{result}")
                steps.append({"node": "Tool Calling", "detail": f"调用 {label}",
                              "time": datetime.now().strftime("%H:%M:%S")})

    return {"tool_context": "\n".join(context_parts), "steps": steps}


def booking(state: AgentState) -> dict:
    """预约节点：信息齐全且用户确认后提交预约，否则给出下一步提示。"""
    slots = state.get("slots", {})
    question = state["question"]
    steps = list(state.get("steps", []))
    confirmed = bool(re.search(r"确认|确定|是的|提交|就这个|没问题", question))
    hint = ""
    result: dict = {}

    if not slots.get("lab_id"):
        hint = "我还不知道你想预约哪间实验室。系统有：人工智能、网络安全、物联网、机器人、云计算、电子电路实验室，请选一间。"
    elif not slots.get("date"):
        hint = "请告诉我预约日期，例如「明天」或「2026-12-25」。"
    elif not (slots.get("start_time") and slots.get("end_time")):
        hint = f"请告诉我想预约 {slots.get('lab_name', '该实验室')} 的时段，例如「14:00 到 16:00」。"
    elif not confirmed:
        hint = (
            f"已查到 {slots.get('lab_name', '该实验室')} 在 {slots['date']} "
            f"{slots['start_time']}-{slots['end_time']} 可预约。请回复「确认预约」提交申请。"
        )
        avail = state.get("tool_context", "")
        if "已被预约" in avail or "\"available\": false" in avail:
            hint = "该时段已被占用或不满足开放时间要求，请换一个时段。"
    else:
        result = json.loads(create_booking_tool.invoke({
            "user_id": state["user_id"], "lab_id": slots["lab_id"],
            "booking_date": slots["date"], "start_time": slots["start_time"],
            "end_time": slots["end_time"], "purpose": "AI 助手提交预约",
        }))
        if result.get("success"):
            hint = (
                f"预约已提交成功，编号 #{result['booking_id']}，"
                f"时间为 {result['date']} {result['start']}-{result['end']}，当前状态：待审核。"
            )
        else:
            hint = f"预约失败：{result.get('reason', '未知原因')}"

    steps.append({"node": "预约 Agent", "detail": hint[:80],
                  "time": datetime.now().strftime("%H:%M:%S")})
    return {"answer_hint": hint, "booking_result": result, "steps": steps}


def respond(state: AgentState) -> dict:
    """组织最终回答所需的消息，真正的流式输出在 SSE 层完成。"""
    hint = state.get("answer_hint", "")
    if not hint:
        if state["intent"] == "query":
            hint = (
                "请结合下面的知识库片段和实时数据回答用户问题。"
                "如果实时数据为空，就只依据知识库回答，不要编造。"
            )
        else:
            hint = "友好地介绍自己的能力，并引导用户提问。"
    system = (
        "你是「实验室智能助手」，服务对象是学生，回答请使用简体中文、简洁清晰、不要编造数据。\n"
        f"知识库片段：\n{state.get('rag_context', '无')}\n\n"
        f"工具实时数据：\n{state.get('tool_context', '无')}\n\n"
        f"回答要点：{hint}\n\n"
        "请严格遵守：只基于以上信息作答，必要时分点说明，不要输出 Markdown 标题。"
    )
    return {
        "answer_messages": [SystemMessage(content=system)] + list(state["messages"]),
        "answer_hint": hint,
    }


def route_after_tools(state: AgentState) -> str:
    return "booking" if state["intent"] == "booking" else "respond"


workflow = StateGraph(AgentState)
workflow.add_node("perceive", perceive)
workflow.add_node("retrieve", retrieve)
workflow.add_node("tools", tools)
workflow.add_node("booking", booking)
workflow.add_node("respond", respond)
workflow.set_entry_point("perceive")
workflow.add_edge("perceive", "retrieve")
workflow.add_edge("retrieve", "tools")
workflow.add_conditional_edges("tools", route_after_tools, {"booking": "booking", "respond": "respond"})
workflow.add_edge("booking", "respond")
workflow.add_edge("respond", END)
agent_graph = workflow.compile()


def build_initial_state(message: str, user_id: int, history: Optional[list] = None) -> AgentState:
    messages: list = []
    for item in (history or [])[-8:]:
        role = item.get("role")
        content = item.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role in ("assistant", "ai"):
            messages.append(AIMessage(content=content))
    messages.append(HumanMessage(content=message))
    return {
        "messages": messages, "user_id": user_id, "question": message,
        "intent": "", "slots": {}, "rag_context": "", "tool_context": "",
        "booking_result": {}, "steps": [], "answer_hint": "", "answer_messages": [],
    }

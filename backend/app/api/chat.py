"""AI 助手接口：普通对话与 SSE 流式对话（含过程节点推送）。"""
import json
from typing import List

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..ai.graph import agent_graph, build_initial_state
from ..ai.llm import get_llm
from ..core.response import ok
from ..core.security import get_current_user
from ..models import User

router = APIRouter(prefix="/api/chat", tags=["AI 助手"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: List[dict] = Field(default_factory=list, description="历史消息 [{role, content}]")
    stream: bool = True


def _sse(event: str, data) -> str:
    payload = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {payload}\n\n"


@router.post("")
async def chat(payload: ChatRequest, user: User = Depends(get_current_user)):
    initial = build_initial_state(payload.message, user.id, payload.history)

    if not payload.stream:
        final = await agent_graph.ainvoke(initial)
        answer = ""
        try:
            answer = get_llm(0.3).invoke(final.get("answer_messages", [])).content
        except Exception:
            answer = final.get("answer_hint") or "抱歉，我暂时无法回答。"
        return ok({
            "answer": answer,
            "steps": final.get("steps", []),
            "booking": final.get("booking_result", {}),
        })

    async def event_generator():
        state = dict(initial)
        try:
            async for event in agent_graph.astream(initial, stream_mode="updates"):
                for _node, update in event.items():
                    state.update(update)
                    for step in update.get("steps", []):
                        yield _sse("step", step)
            yield _sse("steps_done", {"steps": state.get("steps", [])})

            answer = ""
            for chunk in get_llm(0.3).stream(state.get("answer_messages", [])):
                answer += chunk
                yield _sse("token", {"content": chunk})
            yield _sse("done", {
                "answer": answer,
                "booking": state.get("booking_result", {}),
            })
        except Exception as exc:
            yield _sse("error", {"message": str(exc)})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@router.get("/knowledge")
def knowledge_info(_user: User = Depends(get_current_user)):
    from ..ai.rag import load_chunks

    chunks = load_chunks()
    return ok({"files": sorted({c["source"] for c in chunks}), "chunks": len(chunks)})

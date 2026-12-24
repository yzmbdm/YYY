"""大模型与向量化入口。

有 LLM_API_KEY 时使用 OpenAI 兼容协议（DeepSeek 等）；
没有密钥时自动降级为本地确定性模型/哈希向量，保证整条链路可离线跑通。
"""
import hashlib
import math
import re
from typing import Iterable, List

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from ..config import settings


class LocalChatModel:
    """无密钥时的本地模型：实现 invoke / stream / bind_tools 与 LangChain 兼容的接口。"""

    def __init__(self, model: str = "local-heuristic"):
        self.model = model
        self.bound_tools: list = []

    def bind_tools(self, tools: list, **kwargs):
        clone = LocalChatModel(self.model)
        clone.bound_tools = tools or []
        return clone

    def invoke(self, messages: List[BaseMessage], **kwargs) -> AIMessage:
        return AIMessage(content=self._compose(messages))

    def stream(self, messages: List[BaseMessage], **kwargs) -> Iterable[str]:
        text = self._compose(messages)
        # 按中文词组/标点切分，模拟逐字输出
        for chunk in re.findall(r".{1,6}", text, re.S):
            yield chunk

    @staticmethod
    def _compose(messages: List[BaseMessage]) -> str:
        human_texts = [m.content for m in messages if isinstance(m, HumanMessage)]
        question = human_texts[-1] if human_texts else ""
        system_texts = [m.content for m in messages if getattr(m, "type", "") == "system"]
        system = system_texts[-1] if system_texts else ""

        # system prompt 中的「回答要点」是 Agent 已经完成检索与工具调用后的结论
        if "回答要点" in system:
            hint = system.split("回答要点", 1)[1].split("请严格遵守", 1)[0].strip("：:\n ")
            if hint and "请结合" not in hint and "友好地介绍" not in hint:
                return hint
        if "知识库片段" in system:
            snippets = system.split("知识库片段", 1)[1]
            snippets = snippets.split("工具实时数据", 1)[0].strip("：:\n ")
            snippets = re.sub(r"[#*]+", "", snippets)
            snippets = re.sub(r"\n{2,}", "\n", snippets).strip()
            return (
                f"根据实验室管理规定：\n{snippets[:500]}\n\n"
                "以上信息来自实验室知识库。若你需要查询实时空闲情况或提交预约，"
                "可以直接告诉我实验室名称、日期和时段。"
            )
        return (
            "我是实验室智能助手，可以帮你查询实验室与设备、解答预约规则，"
            "也可以直接帮你提交预约。请告诉我你想了解什么？"
        )


class LocalHashEmbeddings:
    """本地哈希向量：无需下载模型、无需联网，适合演示 RAG 流程。"""

    def __init__(self, dim: int = 384):
        self.dim = dim

    def _embed(self, text: str) -> List[float]:
        vec = [0.0] * self.dim
        text = text.lower().strip()
        tokens = re.findall(r"[\u4e00-\u9fa5]|[a-z0-9]+", text)
        # 单字 + 相邻双字，保留中文语义片段
        grams = tokens + ["".join(tokens[i:i + 2]) for i in range(len(tokens) - 1)]
        for g in grams:
            h = hashlib.blake2b(g.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(h[:4], "big") % self.dim
            sign = 1.0 if h[4] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)


def has_llm_key() -> bool:
    return bool(settings.LLM_API_KEY and settings.LLM_API_KEY.strip())


def get_llm(temperature: float = 0.2):
    if not has_llm_key():
        return LocalChatModel()
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=temperature,
        streaming=True,
        max_retries=1,
        timeout=60,
    )


def get_embeddings():
    if has_llm_key() and settings.LLM_EMBEDDING_MODEL:
        return OpenAIEmbeddings(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
            model=settings.LLM_EMBEDDING_MODEL,
        )
    return LocalHashEmbeddings()

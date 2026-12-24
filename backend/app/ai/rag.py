"""RAG 知识库：把 markdown 规则文档切片、向量化并检索。

优先使用 ChromaDB 持久化向量库；若环境未安装 chromadb，自动降级为本地 JSON 向量索引。
"""
import json
import math
from pathlib import Path

from ..config import BASE_DIR, settings
from .llm import get_embeddings

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
LOCAL_INDEX = BASE_DIR / "data" / "knowledge_vectors.json"
CHUNK_SIZE = 240
CHUNK_OVERLAP = 40

_indexed = False
_collection = None
_local_docs: list[dict] = []


def _split_text(text: str, source: str) -> list[dict]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[dict] = []
    buffer = ""
    for para in paragraphs:
        if len(buffer) + len(para) <= CHUNK_SIZE:
            buffer = f"{buffer}\n{para}" if buffer else para
            continue
        if buffer:
            chunks.append({"content": buffer, "source": source})
            buffer = buffer[-CHUNK_OVERLAP:] + "\n" + para
        else:
            buffer = para
    if buffer:
        chunks.append({"content": buffer, "source": source})
    for i, chunk in enumerate(chunks):
        chunk["id"] = f"{Path(source).stem}-{i}"
    return chunks


def load_chunks() -> list[dict]:
    chunks: list[dict] = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        chunks.extend(_split_text(path.read_text(encoding="utf-8"), path.name))
    return chunks


def _ensure_index() -> None:
    global _indexed, _collection, _local_docs
    if _indexed:
        return
    chunks = load_chunks()
    embeddings = get_embeddings()
    vectors = embeddings.embed_documents([c["content"] for c in chunks])

    try:
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        _collection = client.get_or_create_collection(
            name="lab_knowledge", metadata={"hnsw:space": "cosine"}
        )
        _collection.upsert(
            ids=[c["id"] for c in chunks],
            documents=[c["content"] for c in chunks],
            metadatas=[{"source": c["source"]} for c in chunks],
            embeddings=vectors,
        )
    except Exception:
        _collection = None
        LOCAL_INDEX.parent.mkdir(parents=True, exist_ok=True)
        if LOCAL_INDEX.exists():
            try:
                _local_docs = json.loads(LOCAL_INDEX.read_text(encoding="utf-8"))
            except Exception:
                _local_docs = []
        existing = {d["id"] for d in _local_docs}
        for c, v in zip(chunks, vectors):
            if c["id"] not in existing:
                _local_docs.append({**c, "embedding": v})
        LOCAL_INDEX.write_text(json.dumps(_local_docs, ensure_ascii=False), encoding="utf-8")
    _indexed = True


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def search(query: str, k: int = 3) -> list[dict]:
    """返回最相关的知识片段：[{content, source, score}]。"""
    _ensure_index()
    qv = get_embeddings().embed_query(query)
    if _collection is not None:
        try:
            result = _collection.query(
                query_embeddings=[qv], n_results=min(k, 10),
                include=["documents", "metadatas", "distances"],
            )
            docs = result.get("documents") or [[]]
            metas = result.get("metadatas") or [[]]
            dists = result.get("distances") or [[]]
            return [
                {
                    "content": docs[0][i],
                    "source": (metas[0][i] or {}).get("source", ""),
                    "score": round(1 - float(dists[0][i]), 4),
                }
                for i in range(len(docs[0]))
            ]
        except Exception:
            pass
    scores = [(d, _cosine(qv, d["embedding"])) for d in _local_docs]
    scores.sort(key=lambda x: x[1], reverse=True)
    return [
        {"content": d["content"], "source": d["source"], "score": round(s, 4)}
        for d, s in scores[:k]
    ]


def build_context(query: str, k: int = 3) -> tuple[str, list[dict]]:
    hits = search(query, k)
    if not hits:
        return "", []
    context = "\n\n".join(
        f"【{h['source']}】{h['content']}" for h in hits
    )
    return context, hits

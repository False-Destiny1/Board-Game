import uuid
import chromadb
from app.config import get_settings


class ChromaStore:
    """ChromaDB-backed memory store with persistence."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        settings = get_settings()
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=f"memory_{agent_id}",
            metadata={"hnsw:space": "cosine"},
        )

    async def add(self, memory) -> str:
        if not memory.id:
            memory.id = str(uuid.uuid4())
        self.collection.add(
            ids=[memory.id],
            documents=[memory.content],
            embeddings=[memory.embedding],
            metadatas=[{
                "memory_type": memory.memory_type.value,
                "timestamp": int(memory.timestamp.timestamp()),
                "importance": memory.importance,
                "related_agents": ",".join(memory.related_agents),
                "event_type": memory.event_type,
                "accessed_count": memory.accessed_count,
            }],
        )
        return memory.id

    async def search(self, query_embedding: list[float], top_k: int = 10,
                     expr: str | None = None) -> list[dict]:
        where = _parse_expr(expr) if expr else None
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
        )
        memories = []
        if results and results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                meta = results["metadatas"][0][i] if results["metadatas"] else {}
                score = 1.0 - results["distances"][0][i] if results["distances"] else 0.0
                memories.append({
                    "id": doc_id,
                    "content": results["documents"][0][i] if results["documents"] else "",
                    "memory_type": meta.get("memory_type", ""),
                    "timestamp": meta.get("timestamp", 0),
                    "importance": meta.get("importance", 0.0),
                    "score": score,
                    "related_agents": meta.get("related_agents", "").split(","),
                    "event_type": meta.get("event_type", ""),
                    "accessed_count": meta.get("accessed_count", 0),
                })
        return memories

    def count(self) -> int:
        return self.collection.count()

    def drop(self):
        settings = get_settings()
        self.client.delete_collection(f"memory_{self.agent_id}")


def _parse_expr(expr: str) -> dict | None:
    """Convert a simple Milvus-style expression to ChromaDB where filter.

    Supports: memory_type == "EVENT", importance > 5, etc.
    Returns None if unparseable.
    """
    if not expr:
        return None
    expr = expr.strip()
    for op in ["==", ">", "<", ">=", "<="]:
        if op in expr:
            parts = expr.split(op, 1)
            key = parts[0].strip()
            val = parts[1].strip().strip('"').strip("'")
            chroma_op = {"==": "$eq", ">": "$gt", "<": "$lt", ">=": "$gte", "<=": "$lte"}[op]
            try:
                val = float(val)
                if val == int(val):
                    val = int(val)
            except ValueError:
                pass
            return {key: {chroma_op: val}}
    return None

import uuid
import math
from datetime import datetime
from app.models.memory import Memory, MemoryType


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class InMemoryStore:
    """In-memory vector store for local development without Milvus."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self._records: list[dict] = []

    def _record_from_memory(self, memory: Memory) -> dict:
        return {
            "id": memory.id,
            "content": memory.content,
            "memory_type": memory.memory_type.value,
            "timestamp": int(memory.timestamp.timestamp()),
            "importance": memory.importance,
            "embedding": memory.embedding,
            "related_agents": ",".join(memory.related_agents),
            "event_type": memory.event_type,
            "accessed_count": memory.accessed_count,
        }

    async def add(self, memory: Memory) -> str:
        if not memory.id:
            memory.id = str(uuid.uuid4())
        self._records.append(self._record_from_memory(memory))
        return memory.id

    async def search(self, query_embedding: list[float], top_k: int = 10,
                     expr: str | None = None) -> list[dict]:
        scored = []
        for rec in self._records:
            score = _cosine_similarity(query_embedding, rec["embedding"])
            result = {k: v for k, v in rec.items() if k != "embedding"}
            result["score"] = score
            result["related_agents"] = rec["related_agents"].split(",") if rec["related_agents"] else []
            scored.append(result)
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def count(self) -> int:
        return len(self._records)

    def drop(self):
        self._records.clear()

import math
from datetime import datetime
from app.models.memory import Memory
from app.memory.store import MemoryStore
from app.llm.embeddings import embed_text
from app.config import get_settings


class MemoryRetriever:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.store = MemoryStore(agent_id)
        self.settings = get_settings()

    def _compute_recency(self, timestamp: float, current_time: float) -> float:
        hours_ago = (current_time - timestamp) / 3600.0
        return math.exp(-hours_ago / 24.0)  # Decay over ~24 hours

    def _compute_score(self, memory: dict, current_time: float) -> float:
        recency = self._compute_recency(memory["timestamp"], current_time)
        importance = memory["importance"] / 10.0
        relevance = (memory["score"] + 1) / 2  # Normalize COSINE from [-1,1] to [0,1]

        return (
            self.settings.recency_weight * recency
            + self.settings.importance_weight * importance
            + self.settings.relevance_weight * relevance
        )

    async def retrieve(self, query: str, top_k: int | None = None,
                       current_time: datetime | None = None) -> list[dict]:
        if top_k is None:
            top_k = self.settings.retrieval_top_k
        if current_time is None:
            current_time = datetime.now()

        query_embedding = await embed_text(query)
        candidates = await self.store.search(query_embedding, top_k=top_k * 3)

        current_ts = current_time.timestamp()
        for mem in candidates:
            mem["final_score"] = self._compute_score(mem, current_ts)

        candidates.sort(key=lambda m: m["final_score"], reverse=True)
        return candidates[:top_k]

    async def retrieve_for_context(self, event_content: str,
                                    related_agents: list[str]) -> list[dict]:
        """Retrieve memories relevant to current event context."""
        memories = await self.retrieve(event_content, top_k=5)
        # Also retrieve memories about related agents
        for agent in related_agents:
            agent_memories = await self.retrieve(
                f"关于{agent}的事情", top_k=3
            )
            for m in agent_memories:
                if m["id"] not in [mem["id"] for mem in memories]:
                    memories.append(m)
        # Re-sort by final_score
        memories.sort(key=lambda m: m["final_score"], reverse=True)
        return memories[:self.settings.retrieval_top_k]

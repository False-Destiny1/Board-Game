from datetime import datetime
from app.models.memory import Memory, MemoryType
from app.memory.store import MemoryStore
from app.llm.client import generate_text, generate_json
from app.llm.embeddings import embed_text
from app.config import get_settings


class ReflectionEngine:
    def __init__(self, agent_id: str, character_name: str, personality: str):
        self.agent_id = agent_id
        self.character_name = character_name
        self.personality = personality
        self.store = MemoryStore(agent_id)
        self.settings = get_settings()

    async def should_reflect(self) -> bool:
        return self.store.count() >= self.settings.memory_reflection_threshold

    async def generate_questions(self, recent_memories: list[dict]) -> list[str]:
        memory_text = "\n".join([f"- {m['content']}" for m in recent_memories[:20]])
        prompt = f"""你是{self.character_name}，性格：{self.personality}

最近发生了以下事情：
{memory_text}

基于这些经历，提出3个能帮助你深入理解这些事件意义的问题。
用JSON数组格式返回，例如：["问题1", "问题2", "问题3"]"""
        return await generate_json(prompt)

    async def reflect_on_question(self, question: str, memories: list[dict]) -> str:
        memory_text = "\n".join([f"- {m['content']}" for m in memories[:20]])
        prompt = f"""你是{self.character_name}，性格：{self.personality}

你的经历：
{memory_text}

问题：{question}

请用第一人称回答这个问题，给出深刻的洞察（2-3句话）。"""
        return await generate_text(prompt)

    async def reflect(self) -> list[str]:
        if not await self.should_reflect():
            return []

        # Get recent unreflected memories
        recent = await self.store.search([0.0] * self.settings.embedding_dim, top_k=20)
        if not recent:
            return []

        questions = await self.generate_questions(recent)
        reflection_ids = []

        for question in questions:
            answer = await self.reflect_on_question(question, recent)
            embedding = await embed_text(answer)
            memory = Memory(
                agent_id=self.agent_id,
                content=f"[反思] {answer}",
                memory_type=MemoryType.REFLECTION,
                importance=8.0,
                embedding=embedding,
                related_agents=[],
                event_type="reflection",
            )
            mem_id = await self.store.add(memory)
            reflection_ids.append(mem_id)

        return reflection_ids

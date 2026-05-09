from app.models.character import Character
from app.models.memory import Memory, MemoryType
from app.models.event import GameEvent
from app.models.action import Action, ActionType
from app.memory.store import MemoryStore
from app.memory.retrieval import MemoryRetriever
from app.memory.reflection import ReflectionEngine
from app.social.relationship import RelationshipService
from app.llm.client import generate_text, generate_json
from app.llm.embeddings import embed_text


class BaseAgent:
    def __init__(self, character: Character, relationship_service: RelationshipService):
        self.character = character
        self.rs = relationship_service
        self.memory_store = MemoryStore(character.id)
        self.retriever = MemoryRetriever(character.id)
        self.reflection = ReflectionEngine(character.id, character.name, character.personality)

    async def perceive(self, event: GameEvent) -> str:
        context = f"[{event.turn}] [{event.type.value}] {event.content}"
        if event.participants:
            context += f" (涉及: {', '.join(event.participants)})"
        return context

    async def retrieve_memories(self, context: str, related_agents: list[str]) -> list[dict]:
        return await self.retriever.retrieve_for_context(context, related_agents)

    async def think(self, context: str, memories: list[dict]) -> str:
        memory_text = "\n".join([f"- {m['content']}" for m in memories[:8]])
        relationships = self.rs.get_all_for_agent(self.character.id)
        rel_text = "\n".join([f"- {other}: {score:.0f}" for other, score in relationships.items()]) or "- 暂无关系记录"
        prompt = f"""你是{self.character.name}，一个{self.character.character_class}。
性格：{self.character.personality}
背景：{self.character.backstory}
当前心情：{self.character.current_mood}

当前情境：{context}
你的记忆：
{memory_text or '暂无相关记忆'}
你对他人的关系：
{rel_text}

请用第一人称简短描述你此刻内心的想法（2-3句话）。"""
        return await generate_text(prompt)

    async def decide(self, context: str, related_agents: list[str]) -> Action:
        memories = await self.retrieve_memories(context, related_agents)
        thought = await self.think(context, memories)
        prompt = f"""你是{self.character.name}，{self.character.character_class}。
性格：{self.character.personality}
情境：{context}
你的想法：{thought}

请决定你的行动。返回JSON格式：
{{"action_type": "dialogue/move/attack/defend/trade/rest/explore/observe", "content": "你的行动描述", "target": "目标角色id或null"}}"""
        result = await generate_json(prompt)
        return Action(
            agent_id=self.character.id,
            action_type=ActionType(result.get("action_type", "observe")),
            content=result.get("content", "静静观察"),
            target=result.get("target"),
        )

    async def remember_event(self, event: GameEvent):
        importance = await self._assess_importance(event)
        embedding = await embed_text(event.content)
        memory = Memory(
            agent_id=self.character.id,
            content=event.content,
            memory_type=MemoryType.EVENT,
            importance=importance,
            embedding=embedding,
            related_agents=event.participants,
            event_type=event.type.value,
        )
        await self.memory_store.add(memory)

    async def _assess_importance(self, event: GameEvent) -> float:
        try:
            result = await generate_text(
                f"Rate importance 1-10 for {self.character.name}: {event.content}. Return only number."
            )
            return max(1.0, min(10.0, float(result.strip())))
        except (ValueError, TypeError):
            return 5.0

    async def maybe_reflect(self) -> list[str]:
        return await self.reflection.reflect()

from app.agents.base_agent import BaseAgent
from app.llm.client import generate_text, generate_json


async def generate_inner_monologue(agent: BaseAgent, context: str, memories: list[dict], relationships: dict) -> str:
    memory_text = "\n".join([f"- {m['content']}" for m in memories[:5]])
    rel_text = "\n".join([f"- {other}: {score:.0f}" for other, score in relationships.items()]) or "- 暂无"
    prompt = f"""你是{agent.character.name}，{agent.character.character_class}。
性格：{agent.character.personality}
情境：{context}
记忆：{memory_text or '暂无'}
关系：{rel_text}
请用第一人称描述你此刻内心的想法（2-3句话）。"""
    return await generate_text(prompt)


async def generate_preset_choices(agent: BaseAgent, context: str, num_choices: int = 4) -> list[str]:
    prompt = f"""你是{agent.character.name}，{agent.character.character_class}。
性格：{agent.character.personality}
情境：{context}
生成{num_choices}个回复选项，JSON数组格式。"""
    result = await generate_json(prompt)
    return result if isinstance(result, list) else ["好的", "我不同意", "让我想想", "这太危险了"]

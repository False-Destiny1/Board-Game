from langchain_openai import ChatOpenAI
from app.config import get_settings


def get_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        temperature=0.7,
    )


async def generate_text(prompt: str) -> str:
    llm = get_llm()
    response = await llm.ainvoke(prompt)
    return response.content


async def generate_json(prompt: str) -> dict:
    import json
    llm = get_llm()
    response = await llm.ainvoke(prompt + "\n\n请只返回JSON，不要其他文字。")
    return json.loads(response.content)

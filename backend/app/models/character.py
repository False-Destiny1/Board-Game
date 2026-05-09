from pydantic import BaseModel


class CharacterStats(BaseModel):
    hp: int = 100
    max_hp: int = 100
    mp: int = 50
    max_mp: int = 50
    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    charisma: int = 10


class Character(BaseModel):
    id: str
    name: str
    name_en: str
    character_class: str
    personality: str
    backstory: str
    traits: list[str]
    social_role: str
    stats: CharacterStats = CharacterStats()
    current_mood: str = "neutral"
    goals: list[str] = []
    system_prompt: str = ""

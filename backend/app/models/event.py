from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class EventType(str, Enum):
    DIALOGUE = "dialogue"
    COMBAT = "combat"
    MOVEMENT = "movement"
    TRADE = "trade"
    DISCOVERY = "discovery"
    WEATHER = "weather"
    CONFLICT = "conflict"
    QUEST = "quest"
    REST = "rest"
    DEATH = "death"


class GameEvent(BaseModel):
    id: str = ""
    type: EventType
    turn: int
    participants: list[str] = []
    content: str
    location: str = ""
    consequences: dict = {}
    timestamp: datetime = Field(default_factory=datetime.now)

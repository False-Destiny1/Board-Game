from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class MemoryType(str, Enum):
    EVENT = "event"
    REFLECTION = "reflection"
    CONVERSATION = "conversation"


class Memory(BaseModel):
    id: str = ""
    agent_id: str
    content: str
    memory_type: MemoryType = MemoryType.EVENT
    timestamp: datetime = Field(default_factory=datetime.now)
    importance: float = 5.0  # 1-10
    embedding: list[float] = []
    related_agents: list[str] = []
    event_type: str = ""
    accessed_count: int = 0
    last_accessed: datetime | None = None

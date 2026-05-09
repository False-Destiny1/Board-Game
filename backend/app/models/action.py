from enum import Enum
from pydantic import BaseModel


class ActionType(str, Enum):
    DIALOGUE = "dialogue"
    MOVE = "move"
    ATTACK = "attack"
    DEFEND = "defend"
    USE_ITEM = "use_item"
    TRADE = "trade"
    REST = "rest"
    EXPLORE = "explore"
    OBSERVE = "observe"


class Action(BaseModel):
    agent_id: str
    action_type: ActionType
    content: str
    target: str | None = None
    parameters: dict = {}

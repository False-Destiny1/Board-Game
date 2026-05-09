from app.models.character import Character, CharacterStats
from app.models.memory import Memory, MemoryType
from app.models.relationship import Relationship
from app.models.event import GameEvent, EventType
from app.models.action import Action, ActionType


def test_character_creation():
    c = Character(
        id="aera",
        name="艾拉",
        name_en="Aera",
        character_class="游侠",
        personality="冷静、有责任感",
        backstory="曾是王国卫队长",
        traits=["leader", "calm"],
        social_role="领导者",
    )
    assert c.id == "aera"
    assert c.stats.hp == 100


def test_memory_creation():
    m = Memory(agent_id="aera", content="凯恩在战斗中救了我")
    assert m.memory_type == MemoryType.EVENT
    assert m.importance == 5.0


def test_relationship_score_range():
    r = Relationship(agent_from="aera", agent_to="kane", score=75.0)
    assert -100 <= r.score <= 100


def test_game_event():
    e = GameEvent(type=EventType.DIALOGUE, turn=1, content="艾拉说：我们出发吧")
    assert e.type == EventType.DIALOGUE


def test_action():
    a = Action(agent_id="kane", action_type=ActionType.ATTACK, content="挥剑攻击")
    assert a.action_type == ActionType.ATTACK

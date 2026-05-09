from unittest.mock import patch, MagicMock

from app.agents.characters.aera import AERA
from app.agents.characters.kane import KANE
from app.agents.characters.lina import LINA
from app.agents.characters.tom import TOM
from app.agents.characters.sera import SERA
from app.agents.characters.gron import GRON
from app.agents.characters.vela import VELA
from app.agents.characters.darl import DARL
from app.agents.base_agent import BaseAgent
from app.social.relationship import RelationshipService

ALL_CHARACTERS = [AERA, KANE, LINA, TOM, SERA, GRON, VELA, DARL]


def test_all_characters_created():
    assert len(ALL_CHARACTERS) == 8
    assert len(set(c.id for c in ALL_CHARACTERS)) == 8


def test_character_fields():
    for char in ALL_CHARACTERS:
        assert char.id and char.name and char.character_class and char.personality


@patch("app.agents.base_agent.ReflectionEngine")
@patch("app.agents.base_agent.MemoryRetriever")
@patch("app.agents.base_agent.MemoryStore")
def test_agent_initialization(mock_store, mock_retriever, mock_reflection):
    rs = RelationshipService()
    agent = BaseAgent(AERA, rs)
    assert agent.character.id == "aera"
    assert agent.character.name == "艾拉"
    mock_store.assert_called_once_with("aera")
    mock_retriever.assert_called_once_with("aera")
    mock_reflection.assert_called_once_with("aera", "艾拉", AERA.personality)

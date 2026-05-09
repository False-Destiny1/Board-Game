from unittest.mock import patch, AsyncMock, MagicMock
from app.agents.graph import build_agent_graph, AgentState
from app.agents.characters.aera import AERA
from app.agents.base_agent import BaseAgent
from app.social.relationship import RelationshipService


def test_graph_structure():
    graph = build_agent_graph()
    assert graph is not None


@patch("app.agents.base_agent.ReflectionEngine")
@patch("app.agents.base_agent.MemoryRetriever")
@patch("app.agents.base_agent.MemoryStore")
def test_agent_initialization(mock_store, mock_retriever, mock_reflection):
    rs = RelationshipService()
    agent = BaseAgent(AERA, rs)
    assert agent.character.id == "aera"

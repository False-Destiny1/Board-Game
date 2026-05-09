from unittest.mock import patch, MagicMock
from app.simulation.engine import SimulationEngine, SimulationState
from app.agents.base_agent import BaseAgent
from app.agents.characters.aera import AERA
from app.agents.characters.kane import KANE


@patch("app.agents.base_agent.ReflectionEngine")
@patch("app.agents.base_agent.MemoryRetriever")
@patch("app.agents.base_agent.MemoryStore")
def test_engine_init(mock_store, mock_retriever, mock_reflection):
    engine = SimulationEngine()
    assert engine.state == SimulationState.STOPPED and engine.turn == 0


@patch("app.agents.base_agent.ReflectionEngine")
@patch("app.agents.base_agent.MemoryRetriever")
@patch("app.agents.base_agent.MemoryStore")
def test_add_agent(mock_store, mock_retriever, mock_reflection):
    engine = SimulationEngine()
    engine.add_agent(BaseAgent(AERA, engine.rs))
    assert len(engine.agents) == 1


@patch("app.agents.base_agent.ReflectionEngine")
@patch("app.agents.base_agent.MemoryRetriever")
@patch("app.agents.base_agent.MemoryStore")
def test_set_player(mock_store, mock_retriever, mock_reflection):
    engine = SimulationEngine()
    engine.add_agent(BaseAgent(AERA, engine.rs))
    engine.add_agent(BaseAgent(KANE, engine.rs))
    engine.set_player_agent(engine.agents[0])
    assert engine.player_controller.player_agent == engine.agents[0]


def test_speed():
    engine = SimulationEngine()
    engine.set_speed(2.0)
    assert engine._speed == 2.0
    engine.set_speed(0.01)
    assert engine._speed == 0.1

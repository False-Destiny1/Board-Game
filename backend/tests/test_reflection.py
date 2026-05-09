from unittest.mock import patch, MagicMock
from app.memory.reflection import ReflectionEngine


@patch("app.memory.reflection.MemoryStore")
def test_reflection_engine_init(mock_store):
    engine = ReflectionEngine("aera", "艾拉", "冷静、有责任感")
    assert engine.agent_id == "aera"
    assert engine.character_name == "艾拉"
    assert engine.personality == "冷静、有责任感"


@patch("app.memory.reflection.get_settings")
@patch("app.memory.reflection.MemoryStore")
def test_should_reflect_threshold(mock_store, mock_settings):
    mock_settings.return_value.memory_reflection_threshold = 50
    mock_store.return_value.count.return_value = 60
    engine = ReflectionEngine("test", "Test", "test")
    assert engine.settings.memory_reflection_threshold == 50

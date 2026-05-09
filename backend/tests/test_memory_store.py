from app.models.memory import Memory, MemoryType


def test_memory_model_defaults():
    m = Memory(agent_id="aera", content="test memory")
    assert m.memory_type == MemoryType.EVENT
    assert m.importance == 5.0
    assert m.accessed_count == 0
    assert m.embedding == []


def test_memory_with_all_fields():
    m = Memory(
        id="test-123",
        agent_id="kane",
        content="凯恩在战斗中救了艾拉",
        memory_type=MemoryType.EVENT,
        importance=8.0,
        embedding=[0.1] * 1024,
        related_agents=["aera", "kane"],
        event_type="combat",
    )
    assert m.id == "test-123"
    assert len(m.embedding) == 1024
    assert "aera" in m.related_agents

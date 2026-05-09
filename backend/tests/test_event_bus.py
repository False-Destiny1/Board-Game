import pytest
from app.simulation.event_bus import EventBus
from app.models.event import GameEvent, EventType


@pytest.mark.asyncio
async def test_event_bus_subscribe_and_emit():
    bus = EventBus()
    received = []

    async def handler(event: GameEvent):
        received.append(event)

    bus.subscribe(EventType.DIALOGUE, handler)
    event = GameEvent(type=EventType.DIALOGUE, turn=1, content="Hello")
    await bus.emit(event)
    assert len(received) == 1
    assert received[0].content == "Hello"


@pytest.mark.asyncio
async def test_event_bus_subscribe_all():
    bus = EventBus()
    received = []

    async def handler(event: GameEvent):
        received.append(event)

    bus.subscribe_all(handler)
    await bus.emit(GameEvent(type=EventType.DIALOGUE, turn=1, content="A"))
    await bus.emit(GameEvent(type=EventType.COMBAT, turn=1, content="B"))
    assert len(received) == 2


def test_event_history():
    bus = EventBus()
    assert bus.get_history() == []

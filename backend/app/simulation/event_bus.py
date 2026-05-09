import asyncio
from collections import defaultdict
from typing import Callable
from app.models.event import GameEvent, EventType


class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._history: list[GameEvent] = []

    def subscribe(self, event_type: EventType | str, handler: Callable):
        key = event_type.value if isinstance(event_type, EventType) else event_type
        self._handlers[key].append(handler)

    def subscribe_all(self, handler: Callable):
        self._handlers["*"].append(handler)

    async def emit(self, event: GameEvent):
        self._history.append(event)
        key = event.type.value
        handlers = self._handlers.get(key, []) + self._handlers.get("*", [])
        if handlers:
            await asyncio.gather(*[h(event) for h in handlers])

    def get_history(self, event_type: EventType | None = None, limit: int = 100) -> list[GameEvent]:
        if event_type:
            filtered = [e for e in self._history if e.type == event_type]
        else:
            filtered = self._history
        return filtered[-limit:]

    def clear_history(self):
        self._history.clear()

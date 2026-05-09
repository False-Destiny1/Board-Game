import asyncio
from app.models.action import Action
from app.agents.base_agent import BaseAgent


class PlayerController:
    def __init__(self):
        self._pending_action = None
        self._player_agent = None

    def set_player_agent(self, agent: BaseAgent):
        self._player_agent = agent

    @property
    def player_agent(self):
        return self._player_agent

    async def request_input(self) -> Action:
        self._pending_action = asyncio.get_event_loop().create_future()
        return await self._pending_action

    def submit_action(self, action: Action):
        if self._pending_action and not self._pending_action.done():
            self._pending_action.set_result(action)

    def is_waiting(self) -> bool:
        return self._pending_action is not None and not self._pending_action.done()

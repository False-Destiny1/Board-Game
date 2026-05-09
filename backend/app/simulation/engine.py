import asyncio
from enum import Enum
from app.models.event import GameEvent, EventType
from app.models.action import Action, ActionType
from app.agents.base_agent import BaseAgent
from app.agents.graph import run_agent_decision
from app.simulation.event_bus import EventBus
from app.simulation.world import WorldGenerator
from app.simulation.conflict import ConflictResolver
from app.social.relationship import RelationshipService
from app.player.controller import PlayerController


class SimulationState(str, Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"
    WAITING_PLAYER = "waiting_player"


class SimulationEngine:
    def __init__(self):
        self.event_bus = EventBus()
        self.world = WorldGenerator()
        self.rs = RelationshipService()
        self.conflict_resolver = ConflictResolver(self.rs)
        self.player_controller = PlayerController()
        self.agents: list[BaseAgent] = []
        self.state = SimulationState.STOPPED
        self.turn = 0
        self._speed = 1.0
        self._running = False

    def add_agent(self, agent: BaseAgent):
        self.agents.append(agent)

    def set_player_agent(self, agent: BaseAgent):
        self.player_controller.set_player_agent(agent)

    async def start(self):
        self.state = SimulationState.RUNNING
        self._running = True
        while self._running:
            await self.run_turn()
            await asyncio.sleep(self._speed)

    def stop(self):
        self._running = False
        self.state = SimulationState.STOPPED

    def pause(self):
        self.state = SimulationState.PAUSED

    def resume(self):
        self.state = SimulationState.RUNNING

    def set_speed(self, seconds: float):
        self._speed = max(0.1, seconds)

    async def run_turn(self) -> dict:
        self.turn += 1
        agent_ids = [a.character.id for a in self.agents]
        world_events = self.world.generate(self.turn, agent_ids)

        for event in world_events:
            await self.event_bus.emit(event)

        actions = []
        for agent in self.agents:
            if agent == self.player_controller.player_agent:
                self.state = SimulationState.WAITING_PLAYER
                action = await self.player_controller.request_input()
                self.state = SimulationState.RUNNING
            else:
                ev = world_events[0] if world_events else GameEvent(
                    type=EventType.REST, turn=self.turn, content="平静的一天"
                )
                action = await run_agent_decision(agent, ev)
            actions.append(action)

        resolved = self.conflict_resolver.resolve(actions)
        result_events = []
        for action in resolved:
            event = GameEvent(
                type=EventType.DIALOGUE if action.action_type == ActionType.DIALOGUE else EventType.MOVEMENT,
                turn=self.turn,
                participants=[action.agent_id] + ([action.target] if action.target else []),
                content=action.content,
            )
            result_events.append(event)
            await self.event_bus.emit(event)
            if action.target:
                delta = {
                    "dialogue": 2.0,
                    "attack": -15.0,
                    "trade": 5.0,
                    "defend": 8.0,
                }.get(action.action_type.value, 0.0)
                self.rs.update(action.agent_id, action.target, delta, action.content, self.turn)

        for agent in self.agents:
            for event in world_events + result_events:
                await agent.remember_event(event)

        return {
            "turn": self.turn,
            "world_events": world_events,
            "actions": resolved,
            "result_events": result_events,
        }

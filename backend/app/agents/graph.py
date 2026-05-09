from typing import TypedDict
from langgraph.graph import StateGraph, END
from app.models.action import Action
from app.models.event import GameEvent
from app.agents.base_agent import BaseAgent


class AgentState(TypedDict):
    agent: BaseAgent
    event: GameEvent
    context: str
    memories: list[dict]
    thought: str
    action: Action
    reflection_ids: list[str]


async def perceive_node(state: AgentState) -> dict:
    return {"context": await state["agent"].perceive(state["event"])}

async def retrieve_node(state: AgentState) -> dict:
    return {"memories": await state["agent"].retrieve_memories(state["context"], state["event"].participants)}

async def think_node(state: AgentState) -> dict:
    return {"thought": await state["agent"].think(state["context"], state["memories"])}

async def decide_node(state: AgentState) -> dict:
    return {"action": await state["agent"].decide(state["context"], state["event"].participants)}

async def reflect_node(state: AgentState) -> dict:
    return {"reflection_ids": await state["agent"].maybe_reflect()}


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("perceive", perceive_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("think", think_node)
    graph.add_node("decide", decide_node)
    graph.add_node("reflect", reflect_node)
    graph.set_entry_point("perceive")
    graph.add_edge("perceive", "retrieve")
    graph.add_edge("retrieve", "think")
    graph.add_edge("think", "decide")
    graph.add_edge("decide", "reflect")
    graph.add_edge("reflect", END)
    return graph.compile()


agent_graph = build_agent_graph()


async def run_agent_decision(agent: BaseAgent, event: GameEvent) -> Action:
    state = {"agent": agent, "event": event, "context": "", "memories": [], "thought": "", "action": None, "reflection_ids": []}
    result = await agent_graph.ainvoke(state)
    return result["action"]

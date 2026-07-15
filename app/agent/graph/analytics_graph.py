"""
The single Analytics Agent graph.

User Query
  -> Intent Detection Node
  -> Context Builder Node
  -> Tool Selection Node
  -> Execute Tool Node
  -> Response Generation Node
  -> Return Response

This is the ONLY LangGraph graph in the service. All capabilities
(chat, insights, forecast, anomaly detection, recommendations, explain)
are implemented as tools invoked by this single graph -- there is
deliberately no multi-agent orchestration.
"""

from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, StateGraph

from app.agent.nodes.context_builder_node import context_builder_node
from app.agent.nodes.execute_tool_node import execute_tool_node
from app.agent.nodes.intent_detection_node import intent_detection_node
from app.agent.nodes.response_generation_node import response_generation_node
from app.agent.nodes.tool_selection_node import tool_selection_node
from app.agent.state import AgentState


def build_analytics_graph():
    """Construct and compile the LangGraph StateGraph for the Analytics Agent."""
    graph = StateGraph(AgentState)

    graph.add_node("intent_detection", intent_detection_node)
    graph.add_node("context_builder", context_builder_node)
    graph.add_node("tool_selection", tool_selection_node)
    graph.add_node("execute_tool", execute_tool_node)
    graph.add_node("response_generation", response_generation_node)

    graph.set_entry_point("intent_detection")
    graph.add_edge("intent_detection", "context_builder")
    graph.add_edge("context_builder", "tool_selection")
    graph.add_edge("tool_selection", "execute_tool")
    graph.add_edge("execute_tool", "response_generation")
    graph.add_edge("response_generation", END)

    return graph.compile()


@lru_cache
def get_analytics_graph():
    """Singleton accessor for the compiled graph."""
    return build_analytics_graph()

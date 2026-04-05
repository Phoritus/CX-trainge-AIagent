from __future__ import annotations

from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from src.agents.nodes import (
    categorize_node,
    fallback_node,
    finalize_node,
    finance_node,
    route_from_category,
    sales_node,
    support_node,
)
from src.agents.state import GraphState
from src.chains.schema import TriageResponse


def build_triage_graph():
    builder = StateGraph(GraphState)

    builder.add_node("categorize", categorize_node)
    builder.add_node("support", support_node)
    builder.add_node("sales", sales_node)
    builder.add_node("finance", finance_node)
    builder.add_node("fallback", fallback_node)
    builder.add_node("finalize", finalize_node)

    builder.add_edge(START, "categorize")
    builder.add_conditional_edges(
        "categorize",
        route_from_category,
        {
            "support": "support",
            "sales": "sales",
            "finance": "finance",
            "fallback": "fallback",
        },
    )
    builder.add_edge("support", "finalize")
    builder.add_edge("sales", "finalize")
    builder.add_edge("finance", "finalize")
    builder.add_edge("fallback", "finalize")
    builder.add_edge("finalize", END)

    return builder.compile()


triage_graph = build_triage_graph()


async def run_triage(message: str) -> TriageResponse:
    result = await triage_graph.ainvoke(
        {
            "trace_id": str(uuid4()),
            "raw_message": message,
            "route": [],
            "errors": [],
        }
    )
    return result["response"]

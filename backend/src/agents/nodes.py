from __future__ import annotations

from src.agents.state import GraphState
from src.chains.schema import IntegrationResult, TriageResponse
from src.chains.triage_chain import classify_message
from src.utils.errors import format_exception
from src.utils.integrations import create_sales_lead, create_support_ticket, fetch_finance_context


async def categorize_node(state: GraphState) -> GraphState:
    extracted, telemetry = classify_message(state["raw_message"])
    return {
        "extracted": extracted,
        "route": ["categorize"],
        **telemetry,
    }


def route_from_category(state: GraphState) -> str:
    category = state["extracted"].category
    if category in {"support", "sales", "finance"}:
        return category
    return "fallback"


async def support_node(state: GraphState) -> GraphState:
    try:
        integration = await create_support_ticket(
            message=state["raw_message"],
            summary=state["extracted"].summary,
            urgency=state["extracted"].urgency,
        )
        return {"integration": integration, "route": ["support"]}
    except Exception as error:
        details = format_exception(error)
        return {
            "integration": IntegrationResult(
                system="none",
                reference_id="N/A",
                note=f"Support integration failed: {details['message']}",
                payload=details,
            ),
            "errors": [details["message"]],
            "route": ["support_failed"],
        }


async def sales_node(state: GraphState) -> GraphState:
    try:
        integration = await create_sales_lead(
            message=state["raw_message"],
            summary=state["extracted"].summary,
            sentiment=state["extracted"].sentiment,
        )
        return {"integration": integration, "route": ["sales"]}
    except Exception as error:
        details = format_exception(error)
        return {
            "integration": IntegrationResult(
                system="none",
                reference_id="N/A",
                note=f"Sales integration failed: {details['message']}",
                payload=details,
            ),
            "errors": [details["message"]],
            "route": ["sales_failed"],
        }


async def finance_node(state: GraphState) -> GraphState:
    try:
        integration = await fetch_finance_context(
            message=state["raw_message"],
            summary=state["extracted"].summary,
        )
        return {"integration": integration, "route": ["finance"]}
    except Exception as error:
        details = format_exception(error)
        return {
            "integration": IntegrationResult(
                system="none",
                reference_id="N/A",
                note=f"Finance integration failed: {details['message']}",
                payload=details,
            ),
            "errors": [details["message"]],
            "route": ["finance_failed"],
        }


async def fallback_node(_: GraphState) -> GraphState:
    return {
        "integration": IntegrationResult(
            system="none",
            reference_id="N/A",
            note="No integration executed for unknown category.",
            payload={"reason": "unknown_category"},
        ),
        "route": ["fallback"],
    }


async def finalize_node(state: GraphState) -> GraphState:
    extracted = state["extracted"]
    integration = state.get(
        "integration",
        IntegrationResult(
            system="none",
            reference_id="N/A",
            note="No integration executed.",
            payload={},
        ),
    )

    response = TriageResponse(
        trace_id=state["trace_id"],
        category=extracted.category,
        urgency=extracted.urgency,
        sentiment=extracted.sentiment,
        summary=extracted.summary,
        integration=integration,
        route=[*state.get("route", []), "finalize"],
        model_name=state.get("model_name", "rule-based-fallback"),
        estimated_input_tokens=state.get("estimated_input_tokens", 0),
        estimated_output_tokens=state.get("estimated_output_tokens", 0),
        estimated_cost_usd=state.get("estimated_cost_usd", 0.0),
    )
    return {"response": response, "route": ["finalize"]}

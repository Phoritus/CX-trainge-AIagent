from src.agents.nodes import route_from_category
from src.chains.schema import TriageExtraction


def test_route_to_support() -> None:
    state = {
        "extracted": TriageExtraction(
            category="support",
            urgency="medium",
            sentiment="neutral",
            summary="Customer cannot access account settings.",
        )
    }
    assert route_from_category(state) == "support"


def test_route_to_fallback() -> None:
    state = {
        "extracted": TriageExtraction(
            category="unknown",
            urgency="low",
            sentiment="neutral",
            summary="Customer sent an unclear message.",
        )
    }
    assert route_from_category(state) == "fallback"

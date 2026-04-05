from __future__ import annotations

from operator import add
from typing import Annotated

from typing_extensions import TypedDict

from src.chains.schema import IntegrationResult, TriageExtraction, TriageResponse


class GraphState(TypedDict, total=False):
    trace_id: str
    raw_message: str
    extracted: TriageExtraction
    integration: IntegrationResult
    response: TriageResponse
    route: Annotated[list[str], add]
    errors: Annotated[list[str], add]
    model_name: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_cost_usd: float

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Category = Literal["support", "sales", "finance", "unknown"]
Urgency = Literal["low", "medium", "high", "critical"]
Sentiment = Literal["positive", "neutral", "negative"]


class TriageExtraction(BaseModel):
    category: Category = Field(
        description="Ticket destination: support, sales, finance, or unknown."
    )
    urgency: Urgency = Field(
        description="Customer urgency based on business impact and emotional tone."
    )
    sentiment: Sentiment = Field(description="Overall sentiment of the message.")
    summary: str = Field(
        min_length=8,
        max_length=300,
        description="One concise sentence summarizing the customer request.",
    )


class IntegrationResult(BaseModel):
    system: Literal["zendesk", "salesforce", "omise", "none"]
    reference_id: str
    url: str | None = None
    note: str
    payload: dict[str, Any] = Field(default_factory=dict)


class TriageResponse(BaseModel):
    trace_id: str
    category: Category
    urgency: Urgency
    sentiment: Sentiment
    summary: str
    integration: IntegrationResult
    route: list[str] = Field(default_factory=list)
    model_name: str
    estimated_input_tokens: int = 0
    estimated_output_tokens: int = 0
    estimated_cost_usd: float = 0.0

from __future__ import annotations

from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.chains.schema import TriageExtraction
from src.utils.config import get_llm_config, get_settings
from src.utils.token_cost import estimate_cost_usd, estimate_tokens

PROMPT_PATH = Path(__file__).resolve().parents[2] / "prompts" / "triage_prompt.txt"


def _load_system_prompt() -> str:
    if PROMPT_PATH.exists():
        return PROMPT_PATH.read_text(encoding="utf-8").strip()
    return (
        "Classify CX messages into support/sales/finance/unknown and return "
        "urgency, sentiment, and summary."
    )


def _category_from_keywords(text: str) -> str:
    if any(keyword in text for keyword in ["buy", "pricing", "demo", "quote", "subscribe", "plan"]):
        return "sales"
    if any(
        keyword in text
        for keyword in ["refund", "charged", "charge", "billing", "invoice", "payment", "chrg_"]
    ):
        return "finance"
    if any(
        keyword in text
        for keyword in ["error", "bug", "issue", "cannot", "can't", "broken", "problem", "not working"]
    ):
        return "support"
    return "unknown"


def _urgency_from_keywords(text: str) -> str:
    if any(keyword in text for keyword in ["asap", "immediately", "urgent", "critical", "outage"]):
        return "high"
    if any(keyword in text for keyword in ["angry", "furious", "lawsuit", "fraud", "scam"]):
        return "critical"
    if any(keyword in text for keyword in ["soon", "today", "stuck", "blocked"]):
        return "medium"
    return "low"


def _sentiment_from_keywords(text: str) -> str:
    if any(keyword in text for keyword in ["angry", "upset", "hate", "awful", "terrible", "frustrated"]):
        return "negative"
    if any(keyword in text for keyword in ["thanks", "great", "love", "excellent"]):
        return "positive"
    return "neutral"


def _fallback_triage(message: str) -> TriageExtraction:
    normalized = " ".join(message.split())
    summary = normalized[:300].rstrip()
    if len(normalized) > 300:
        summary = f"{normalized[:297].rstrip()}..."
    if len(summary) < 8:
        summary = "Customer submitted a short message requiring triage."

    lower = normalized.lower()
    return TriageExtraction(
        category=_category_from_keywords(lower),
        urgency=_urgency_from_keywords(lower),
        sentiment=_sentiment_from_keywords(lower),
        summary=summary,
    )


def classify_message(message: str) -> tuple[TriageExtraction, dict[str, str | int | float]]:
    settings = get_settings()
    llm_config = get_llm_config()

    estimated_input_tokens = estimate_tokens(message)

    if not settings.groq_api_key:
        extracted = _fallback_triage(message)
        estimated_output_tokens = estimate_tokens(extracted.model_dump_json())
        return extracted, {
            "model_name": "rule-based-fallback",
            "estimated_input_tokens": estimated_input_tokens,
            "estimated_output_tokens": estimated_output_tokens,
            "estimated_cost_usd": 0.0,
        }

    try:
        llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=llm_config.model_name,
            temperature=llm_config.temperature,
            model_kwargs={"top_p": llm_config.top_p},
        )
        structured_llm = llm.with_structured_output(TriageExtraction)
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", _load_system_prompt()),
                ("human", "Customer message:\n{customer_message}"),
            ]
        )
        chain = prompt | structured_llm
        extracted = chain.invoke({"customer_message": message})
        estimated_output_tokens = estimate_tokens(extracted.model_dump_json())
        estimated_cost_usd = estimate_cost_usd(
            llm_config.model_name,
            input_tokens=estimated_input_tokens,
            output_tokens=estimated_output_tokens,
        )
        return extracted, {
            "model_name": llm_config.model_name,
            "estimated_input_tokens": estimated_input_tokens,
            "estimated_output_tokens": estimated_output_tokens,
            "estimated_cost_usd": estimated_cost_usd,
        }
    except Exception:
        extracted = _fallback_triage(message)
        estimated_output_tokens = estimate_tokens(extracted.model_dump_json())
        return extracted, {
            "model_name": "rule-based-fallback",
            "estimated_input_tokens": estimated_input_tokens,
            "estimated_output_tokens": estimated_output_tokens,
            "estimated_cost_usd": 0.0,
        }

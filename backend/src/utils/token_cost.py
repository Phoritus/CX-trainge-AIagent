from __future__ import annotations

MODEL_PRICING_PER_MILLION = {
    "llama-3.3-70b-versatile": {"input": 0.59, "output": 0.79},
    "llama-3.1-8b-instant": {"input": 0.05, "output": 0.08},
}


def estimate_tokens(text: str) -> int:
    """Use a conservative char-to-token approximation for quick telemetry."""
    normalized = " ".join(text.split())
    return max(1, len(normalized) // 4)


def estimate_cost_usd(model_name: str, input_tokens: int, output_tokens: int) -> float:
    pricing = MODEL_PRICING_PER_MILLION.get(model_name)
    if not pricing:
        return 0.0

    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    return round(input_cost + output_cost, 6)

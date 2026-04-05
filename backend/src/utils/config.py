from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class LLMConfig:
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.1
    top_p: float = 0.9


@dataclass(frozen=True)
class Settings:
    groq_api_key: str | None
    use_mock_integrations: bool
    zendesk_url: str
    zendesk_api_token: str | None
    salesforce_url: str
    salesforce_api_token: str | None
    omise_base_url: str
    omise_secret_key: str | None


def _as_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@lru_cache
def get_settings() -> Settings:
    return Settings(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        use_mock_integrations=_as_bool(os.getenv("USE_MOCK_INTEGRATIONS"), default=True),
        zendesk_url=os.getenv("ZENDESK_URL", "").strip(),
        zendesk_api_token=os.getenv("ZENDESK_API_TOKEN"),
        salesforce_url=os.getenv("SALESFORCE_URL", "").strip(),
        salesforce_api_token=os.getenv("SALESFORCE_API_TOKEN"),
        omise_base_url=os.getenv("OMISE_BASE_URL", "").strip(),
        omise_secret_key=os.getenv("OMISE_SECRET_KEY"),
    )


@lru_cache
def get_llm_config() -> LLMConfig:
    config_path = ROOT_DIR / "configs" / "llm.json"
    if not config_path.exists():
        return LLMConfig()

    with config_path.open("r", encoding="utf-8") as config_file:
        data = json.load(config_file)

    return LLMConfig(
        model_name=data.get("model_name", LLMConfig.model_name),
        temperature=float(data.get("temperature", LLMConfig.temperature)),
        top_p=float(data.get("top_p", LLMConfig.top_p)),
    )

from __future__ import annotations

import re
from uuid import uuid4

import httpx

from src.chains.schema import IntegrationResult
from src.utils.config import get_settings
from src.utils.errors import ExternalServiceError

CHARGE_ID_PATTERN = re.compile(r"\bCHRG_[A-Z0-9]+\b", re.IGNORECASE)


def extract_charge_id(message: str) -> str | None:
    match = CHARGE_ID_PATTERN.search(message)
    if not match:
        return None
    return match.group(0).upper()


def _mock_reference(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8].upper()}"


def _safe_json(response: httpx.Response) -> dict:
    try:
        data = response.json()
        return data if isinstance(data, dict) else {"data": data}
    except ValueError:
        return {"raw_text": response.text[:3000]}


def _bearer_header(token: str | None) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"} if token else {}


async def create_support_ticket(message: str, summary: str, urgency: str) -> IntegrationResult:
    settings = get_settings()

    if settings.use_mock_integrations or not settings.zendesk_url:
        reference_id = _mock_reference("ZD")
        return IntegrationResult(
            system="zendesk",
            reference_id=reference_id,
            url=f"https://example.zendesk.com/agent/tickets/{reference_id}",
            note="Mock Zendesk ticket created from AI triage.",
            payload={"summary": summary, "urgency": urgency},
        )

    payload = {
        "ticket": {
            "subject": f"[{urgency.upper()}] CX Triage",
            "comment": {"body": f"Customer message:\n{message}\n\nAI summary:\n{summary}"},
            "priority": urgency,
        }
    }

    headers = {"Content-Type": "application/json", **_bearer_header(settings.zendesk_api_token)}
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(settings.zendesk_url, json=payload, headers=headers)

    if response.is_error:
        raise ExternalServiceError(
            f"Zendesk request failed with status {response.status_code}: {response.text[:300]}"
        )

    data = _safe_json(response)
    reference_id = str(data.get("id") or data.get("ticket", {}).get("id") or _mock_reference("ZD"))
    url = data.get("url") or f"{settings.zendesk_url.rstrip('.json')}/{reference_id}"
    return IntegrationResult(
        system="zendesk",
        reference_id=reference_id,
        url=url,
        note="Zendesk ticket created successfully.",
        payload=data,
    )


async def create_sales_lead(message: str, summary: str, sentiment: str) -> IntegrationResult:
    settings = get_settings()

    if settings.use_mock_integrations or not settings.salesforce_url:
        reference_id = _mock_reference("SF")
        return IntegrationResult(
            system="salesforce",
            reference_id=reference_id,
            url=f"https://example.my.salesforce.com/lightning/r/Lead/{reference_id}/view",
            note="Mock Salesforce lead created from AI triage.",
            payload={"summary": summary, "sentiment": sentiment},
        )

    payload = {
        "Company": "Inbound CX Prospect",
        "LastName": "Unknown",
        "Description": f"Customer message:\n{message}\n\nAI summary:\n{summary}",
        "LeadSource": "CX Triage Agent",
    }

    headers = {"Content-Type": "application/json", **_bearer_header(settings.salesforce_api_token)}
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(settings.salesforce_url, json=payload, headers=headers)

    if response.is_error:
        raise ExternalServiceError(
            f"Salesforce request failed with status {response.status_code}: {response.text[:300]}"
        )

    data = _safe_json(response)
    reference_id = str(data.get("id") or _mock_reference("SF"))
    url = data.get("url") or f"{settings.salesforce_url.rstrip('/')}/{reference_id}"
    return IntegrationResult(
        system="salesforce",
        reference_id=reference_id,
        url=url,
        note="Salesforce lead created successfully.",
        payload=data,
    )


async def fetch_finance_context(message: str, summary: str) -> IntegrationResult:
    settings = get_settings()
    charge_id = extract_charge_id(message) or "CHRG_UNKNOWN"

    if settings.use_mock_integrations or not settings.omise_base_url:
        status = "failed" if charge_id.endswith("9999") else "successful"
        note = (
            f"AI Note: Checked, item {charge_id} status is Failed (payment unsuccessful). "
            "Please inform the customer and suggest retry or new payment method."
            if status == "failed"
            else f"AI Note: Checked, item {charge_id} status is Successful. Verify fulfillment/delivery next."
        )
        return IntegrationResult(
            system="omise",
            reference_id=charge_id,
            url=f"https://dashboard.omise.co/charges/{charge_id}",
            note=note,
            payload={"status": status, "summary": summary, "source": "mock"},
        )

    endpoint = f"{settings.omise_base_url.rstrip('/')}/charges/{charge_id}"
    headers = {"Content-Type": "application/json"}
    if settings.omise_secret_key:
        headers["Authorization"] = f"Bearer {settings.omise_secret_key}"

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(endpoint, headers=headers)

    if response.is_error:
        raise ExternalServiceError(
            f"Omise request failed with status {response.status_code}: {response.text[:300]}"
        )

    data = _safe_json(response)
    status = str(data.get("status", "unknown")).lower()
    if status in {"failed", "expired", "reversed"}:
        note = (
            f"AI Note: Checked, item {charge_id} status is {status.title()} (payment unsuccessful). "
            "Please inform the customer and suggest a new payment attempt."
        )
    else:
        note = (
            f"AI Note: Charge {charge_id} returned status {status.title()}. "
            "Please continue finance verification with this context."
        )

    return IntegrationResult(
        system="omise",
        reference_id=charge_id,
        url=f"https://dashboard.omise.co/charges/{charge_id}",
        note=note,
        payload=data,
    )

from fastapi.testclient import TestClient

from main import app
from src.chains.schema import IntegrationResult, TriageResponse

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_triage_endpoint(monkeypatch) -> None:
    async def fake_run_triage(_: str) -> TriageResponse:
        return TriageResponse(
            trace_id="trace-test",
            category="finance",
            urgency="high",
            sentiment="negative",
            summary="Customer reports payment was deducted but item not received.",
            integration=IntegrationResult(
                system="omise",
                reference_id="CHRG_9999",
                url="https://dashboard.omise.co/charges/CHRG_9999",
                note="AI Note: Checked, item CHRG_9999 status is Failed (payment unsuccessful).",
                payload={"status": "failed"},
            ),
            route=["categorize", "finance", "finalize"],
            model_name="rule-based-fallback",
            estimated_input_tokens=20,
            estimated_output_tokens=50,
            estimated_cost_usd=0.0,
        )

    monkeypatch.setattr("main.run_triage", fake_run_triage)

    response = client.post(
        "/api/triage",
        json={"message": "Item CHRG_9999 deducted my money but I did not receive the item."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "finance"
    assert body["integration"]["system"] == "omise"
    assert body["integration"]["reference_id"] == "CHRG_9999"

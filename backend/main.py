from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.agents.graph import run_triage
from src.chains.schema import TriageResponse


class TriageRequest(BaseModel):
    message: str = Field(min_length=8, max_length=4000)


app = FastAPI(
    title="CX Triage Agent",
    description="LangGraph-based customer message triage with routing to external systems.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/triage", response_model=TriageResponse)
async def triage(payload: TriageRequest) -> TriageResponse:
    try:
        return await run_triage(payload.message)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Triage failed: {error}") from error

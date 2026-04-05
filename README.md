# CX Triage Agent

Enterprise-style AI triage system with:

- `backend/`: FastAPI + LangChain + LangGraph + Groq + external integration nodes
- `frontend/`: React + TypeScript + Tailwind internal dashboard

## Project Structure

```text
backend/
├── configs/
├── data/
├── prompts/
├── src/
│   ├── agents/
│   ├── chains/
│   ├── embeddings/
│   └── utils/
├── tests/
├── .env
├── Dockerfile
├── main.py
└── pyproject.toml

frontend/
├── src/
├── .env.example
├── package.json
└── vite.config.ts
```

## Quick Start

### Backend

```bash
cd backend
uv sync
uv run uvicorn main:app --reload --port 8080
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## API

- `GET /health`
- `POST /api/triage`

Sample payload:

```json
{
  "message": "Item CHRG_9999 deducted my money but I didn't receive the item."
}
```

## LangGraph Workflow

`React UI` -> `FastAPI /api/triage` -> `Categorize Node (Groq Structured Output)` -> `Conditional Route` -> `Support|Sales|Finance Node` -> `FastAPI Response` -> `React Dashboard`

## Testing

```bash
cd backend
uv run pytest -q
```

## Deployment

- Backend container: see `backend/Dockerfile` and `backend/README.md` for Google Cloud Run flow.
- Frontend hosting: see `frontend/README.md` for Vercel/Netlify setup.

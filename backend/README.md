# CX Triage Backend

FastAPI + LangChain + LangGraph backend for automated CX triage.

## Local Run (uv)

```bash
uv sync
uv run uvicorn main:app --reload --port 8080
```

Health check:

```bash
curl http://localhost:8080/health
```

## Environment

Configure values in `.env`:

- `GROQ_API_KEY`
- `USE_MOCK_INTEGRATIONS`
- `ZENDESK_URL`
- `ZENDESK_API_TOKEN`
- `SALESFORCE_URL`
- `SALESFORCE_API_TOKEN`
- `OMISE_BASE_URL`
- `OMISE_SECRET_KEY`

## Test

```bash
uv run pytest -q
```

## Docker Build

```bash
docker build -t cx-triage-backend .
```

```bash
docker run --rm -p 8080:8080 --env-file .env cx-triage-backend
```

## Google Cloud Run (example)

```bash
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID
gcloud artifacts repositories create cx-triage --repository-format=docker --location=asia-southeast1

docker build -t asia-southeast1-docker.pkg.dev/YOUR_GCP_PROJECT_ID/cx-triage/backend:latest .
docker push asia-southeast1-docker.pkg.dev/YOUR_GCP_PROJECT_ID/cx-triage/backend:latest

gcloud run deploy cx-triage-backend \
  --image asia-southeast1-docker.pkg.dev/YOUR_GCP_PROJECT_ID/cx-triage/backend:latest \
  --region asia-southeast1 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars USE_MOCK_INTEGRATIONS=false \
  --set-secrets GROQ_API_KEY=GROQ_API_KEY:latest
```

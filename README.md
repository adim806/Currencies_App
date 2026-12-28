# Currency Converter (DevOps Take-Home)

Homework project: Flask API, web UI, Docker, Helm, tests, and CI/CD (stages 1–6).

## Prerequisites

- Python 3.11+ recommended

## Run locally

```powershell
cd "C:\Users\USER\Desktop\HW convert currencies"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
flask --app app run --port 8000
```

Open **http://localhost:8000/** in a browser to use the converter UI.

### UI hosting (stage 2)

The frontend is **plain HTML/CSS/JS** served by the same Flask process (`app/templates` + `app/static`). That keeps local dev and the upcoming single Docker image simple. A separate static-only container is possible but was not used here.

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/currencies` | Supported currency codes (USD, EUR, GBP, JPY) |
| POST | `/convert` | Convert an amount between currencies |

### POST `/convert`

Request body (JSON):

```json
{"amount": 100, "from": "USD", "to": "EUR"}
```

Response (example):

```json
{
  "amount": 100,
  "from": "USD",
  "to": "EUR",
  "rate": 0.92,
  "result": 92.0
}
```

Rates are hardcoded in `app/converter.py` (units per 1 USD).

### Manual checks

```powershell
curl http://localhost:8000/health
curl http://localhost:8000/currencies
curl -X POST http://localhost:8000/convert -H "Content-Type: application/json" -d "{\"amount\": 100, \"from\": \"USD\", \"to\": \"EUR\"}"
```

## Docker (stage 3)

Build and run the API and UI in one container on port **8000**:

```powershell
docker build -t currency-converter:local .
docker run --rm -p 8000:8000 currency-converter:local
```

Then open **http://localhost:8000/** (stop any local `flask` process using the same port first).

The image uses **Gunicorn** (`wsgi:app`) instead of the Flask development server.

## Helm (stage 4)

Chart path: [`helm/currency-converter`](helm/currency-converter).

It deploys:

- **Deployment** — replica count from `replicaCount` in `values.yaml`
- **Service** — exposes port **8000** (ClusterIP by default)
- **Ingress** (optional) — set `ingress.enabled: true` in values

Local Docker tag: `currency-converter:local`. After CI pushes to GitHub, [`values.yaml`](helm/currency-converter/values.yaml) points at `ghcr.io/<owner>/<repo>:<commit-sha>`.

```powershell
# Render manifests (no cluster required)
helm template currency-converter ./helm/currency-converter

# Install on a cluster (load image into the cluster first for local tags, e.g. kind)
helm upgrade --install currency-converter ./helm/currency-converter `
  --namespace currency-converter --create-namespace

# Example: more replicas + custom image tag (CI will update this later)
helm upgrade --install currency-converter ./helm/currency-converter `
  --set replicaCount=2 --set image.tag=abc123
```

Access with port-forward:

```powershell
kubectl port-forward svc/currency-converter 8080:8000 -n currency-converter
```

Then open **http://127.0.0.1:8080/**.

## Tests (stage 5)

Install dev dependencies (includes pytest) and run unit tests:

```powershell
.\.venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
```

`pytest` (without extra flags) runs **unit tests only**. They use Flask's test client — no server or Docker required.

Covered endpoints include `GET /health` and `POST /convert` (success and error cases), plus conversion logic in `app/converter.py`.

### Bonus: integration tests (Docker)

These build `currency-converter:local`, start a container, and call `/health` and `/convert` over HTTP:

```powershell
pytest -m integration
```

Requires Docker Desktop running. They are **not** run by default, so a local `pytest` stays fast.

### Lint locally

```powershell
ruff check .
```

## CI/CD (stage 6)

Workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

| Trigger | What runs |
|---------|-----------|
| Pull request | `ruff check .` + `pytest -m "not integration"` |
| Push to `main` | Same tests, then build/push Docker image to **GHCR**, then commit updated Helm `image.repository` / `image.tag` |

**Image registry:** `ghcr.io/<github-owner>/<repo-name>` (always **lowercase** — GHCR requires it) with tags `<full-commit-sha>` and `latest`. For this repo that is `ghcr.io/adim806/currencies_app`.

No extra registry secrets are required — the workflow uses `GITHUB_TOKEN` with `packages: write`.

Helm commits from CI use `[skip ci]` so the pipeline does not loop on its own tag-bump commits.

After the first image push, set the GHCR package visibility to **Public** (GitHub → Packages → this package → Package settings), so a local Kubernetes cluster can pull without credentials.

Later stages will add Kubernetes (IaC) and ArgoCD.
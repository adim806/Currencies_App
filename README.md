# Currency Converter (DevOps Take-Home)

Homework project: Flask API for currency conversion, with a simple web UI (stages 1–2).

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

Later stages will add Helm, CI/CD, Kubernetes, and ArgoCD.
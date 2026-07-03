# Stats API — CORS-Aware Metrics Service

A FastAPI service that computes descriptive statistics and enforces a strict
per-origin CORS policy.

## Files

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application |
| `requirements.txt` | Python dependencies |
| `render.yaml` | Render.com deployment config |

## Local testing

```bash
# 1. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
uvicorn main:app --reload

# 4. Test the endpoint
curl "http://localhost:8000/stats?values=1,2,3,4,5"
```

## Deployment (Render — free, no credit card)

See the step-by-step walkthrough artifact for full deployment instructions.

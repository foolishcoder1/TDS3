import time
import uuid

from fastapi import FastAPI, Request, Response, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# ── Configuration ────────────────────────────────────────────────────────────
EMAIL = "23f2004185@ds.study.iitm.ac.in"
ALLOWED_ORIGIN = "https://dash-y5z99x.example.com"

# ── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(title="Stats API")

# We do NOT use FastAPI's built-in CORSMiddleware because it adds a wildcard
# fallback.  Instead we handle CORS manually in the middleware below so we
# can:
#   • return the ACAO header only for the one allowed origin
#   • return nothing (no header) for every other origin
# ─────────────────────────────────────────────────────────────────────────────

@app.middleware("http")
async def cors_and_meta_middleware(request: Request, call_next):
    origin = request.headers.get("origin", "")
    request_id = str(uuid.uuid4())
    start = time.perf_counter()

    # ── Preflight (OPTIONS) ──────────────────────────────────────────────────
    if request.method == "OPTIONS":
        if origin == ALLOWED_ORIGIN:
            headers = {
                "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Max-Age": "600",
                "X-Request-ID": request_id,
                "X-Process-Time": f"{time.perf_counter() - start:.6f}",
            }
            return Response(status_code=204, headers=headers)
        else:
            # Reject preflight from disallowed origins — no ACAO header
            return Response(
                status_code=403,
                headers={
                    "X-Request-ID": request_id,
                    "X-Process-Time": f"{time.perf_counter() - start:.6f}",
                },
            )

    # ── Regular request ──────────────────────────────────────────────────────
    response: Response = await call_next(request)
    elapsed = time.perf_counter() - start

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{elapsed:.6f}"

    # Only add CORS header for the allowed origin
    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN

    return response


# ── Endpoint ─────────────────────────────────────────────────────────────────

@app.get("/stats")
async def get_stats(values: str = Query(..., description="Comma-separated integers")):
    """
    Compute descriptive statistics for a list of integers.

    Example:
        GET /stats?values=1,2,3,4,5
    """
    # Parse the comma-separated integers
    nums = [int(v.strip()) for v in values.split(",") if v.strip()]

    n = len(nums)
    total = sum(nums)
    minimum = min(nums)
    maximum = max(nums)
    mean = total / n

    return {
        "email": EMAIL,
        "count": n,
        "sum": total,
        "min": minimum,
        "max": maximum,
        "mean": round(mean, 6),   # six decimal places; well within ±0.01
    }


# ── Local dev entry-point ────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

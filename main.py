import json
import time
import uuid
from collections import deque

from fastapi import FastAPI, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

EMAIL = "23f3003688@ds.study.iitm.ac.in"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

START_TIME = time.time()

# Keep last 1000 logs in memory
LOGS = deque(maxlen=1000)

# Prometheus counter
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP requests"
)


@app.middleware("http")
async def metrics_and_logging(request: Request, call_next):
    REQUEST_COUNTER.inc()

    request_id = str(uuid.uuid4())

    response = await call_next(request)

    LOGS.append(
        {
            "level": "INFO",
            "ts": time.time(),
            "path": request.url.path,
            "request_id": request_id,
        }
    )

    response.headers["X-Request-ID"] = request_id

    return response


@app.get("/")
def root():
    return {"message": "Observability API running"}


@app.get("/work")
def work(n: int = Query(...)):
    # simulate K units of work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n,
    }


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME,
    }


@app.get("/logs/tail")
def tail(limit: int = 10):
    if limit < 0:
        limit = 0

    return list(LOGS)[-limit:]
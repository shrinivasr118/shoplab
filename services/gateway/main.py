import os

import httpx
from fastapi import FastAPI, Response

from common.telemetry import setup

app = FastAPI(title="gateway")
setup(app, "gateway")

ORDERS_URL = os.getenv("ORDERS_URL", "http://orders:8000")
client = httpx.AsyncClient(timeout=5.0)


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/api/orders/{order_id}")
async def get_order(order_id: int):
    r = await client.get(f"{ORDERS_URL}/orders/{order_id}")
    return Response(content=r.content, status_code=r.status_code, media_type="application/json")
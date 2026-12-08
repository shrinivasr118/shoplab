import json
import os

import httpx
import redis.asyncio as aioredis
from fastapi import FastAPI, HTTPException
from opentelemetry.instrumentation.redis import RedisInstrumentor

from common.telemetry import setup

app = FastAPI(title="orders")
setup(app, "orders")
RedisInstrumentor().instrument()

INVENTORY_URL = os.getenv("INVENTORY_URL", "http://inventory:8000")
cache = aioredis.Redis(host=os.getenv("REDIS_HOST", "redis"), port=6379, decode_responses=True)
client = httpx.AsyncClient(timeout=5.0)


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    # Skeleton placeholder: an order's item id equals its order id.
    key = f"order:{order_id}"
    cached = await cache.get(key)
    if cached:
        return {**json.loads(cached), "cache": "hit"}
    resp = await client.get(f"{INVENTORY_URL}/stock/{order_id}")
    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="order not found")
    resp.raise_for_status()  # inventory 5xx becomes a 5xx here
    order = {"order_id": order_id, "item": resp.json()}
    await cache.set(key, json.dumps(order), ex=30)
    return {**order, "cache": "miss"}
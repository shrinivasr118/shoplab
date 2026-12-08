import os

import psycopg
from fastapi import FastAPI, HTTPException
from opentelemetry.instrumentation.psycopg import PsycopgInstrumentor

from common.telemetry import setup

app = FastAPI(title="inventory")
setup(app, "inventory")
PsycopgInstrumentor().instrument()

DSN = os.getenv("DATABASE_URL", "postgresql://shop:shop@postgres:5432/shop")


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/stock/{item_id}")
def stock(item_id: int):
    # Sync endpoint on purpose: runs in FastAPI's threadpool, and the psycopg
    # instrumentation is most reliable on sync connections.
    with psycopg.connect(DSN) as conn:
        row = conn.execute("SELECT id, name, qty FROM items WHERE id = %s", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="item not found")
    return {"id": row[0], "name": row[1], "qty": row[2]}
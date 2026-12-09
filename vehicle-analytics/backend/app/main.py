import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal

import asyncpg
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.db import database
from app.schemas import EventInsertResult, VehicleEvent, VehicleEventCreate


@asynccontextmanager
async def lifespan(_: FastAPI):
    await database.connect()
    try:
        yield
    finally:
        await database.close()


app = FastAPI(title="Vehicle Analytics API", version="1.0.0", lifespan=lifespan)
LOG = logging.getLogger(__name__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    try:
        await database.pool.fetchval("SELECT 1")
    except (asyncpg.PostgresError, asyncpg.InterfaceError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ok", "database": "connected"}


@app.post("/api/events", response_model=EventInsertResult, status_code=201)
async def create_event(payload: VehicleEventCreate) -> EventInsertResult:
    query = """
        INSERT INTO vehicle_events (
            source_id, pipeline_session_id, track_id, line_id, vehicle_type,
            vehicle_color, direction, confidence, color_confidence, crossed_at
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
        ON CONFLICT (source_id, pipeline_session_id, track_id, line_id) DO NOTHING
        RETURNING *
    """
    try:
        row = await database.pool.fetchrow(
            query,
            payload.source_id,
            payload.pipeline_session_id,
            payload.track_id,
            payload.line_id,
            payload.vehicle_type,
            payload.vehicle_color,
            payload.direction,
            payload.confidence,
            payload.color_confidence,
            payload.crossed_at,
        )
    except (asyncpg.PostgresError, asyncpg.InterfaceError) as exc:
        LOG.exception("Event insert failed")
        raise HTTPException(status_code=503, detail="Could not persist event") from exc
    return EventInsertResult(inserted=row is not None, event=VehicleEvent(**dict(row)) if row else None)


@app.get("/api/events", response_model=list[VehicleEvent])
async def list_events(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[VehicleEvent]:
    rows = await database.pool.fetch(
        "SELECT * FROM vehicle_events ORDER BY crossed_at DESC, id DESC LIMIT $1 OFFSET $2",
        limit,
        offset,
    )
    return [VehicleEvent(**dict(row)) for row in rows]


@app.get("/api/analytics/summary")
async def summary() -> dict:
    pool = database.pool
    total = await pool.fetchval("SELECT COUNT(*) FROM vehicle_events")
    types = await pool.fetch(
        "SELECT vehicle_type AS label, COUNT(*) AS count FROM vehicle_events GROUP BY vehicle_type ORDER BY count DESC, label"
    )
    colors = await pool.fetch(
        "SELECT vehicle_color AS label, COUNT(*) AS count FROM vehicle_events GROUP BY vehicle_color ORDER BY count DESC, label"
    )
    directions = await pool.fetch(
        "SELECT direction AS label, COUNT(*) AS count FROM vehicle_events GROUP BY direction ORDER BY label"
    )
    return {
        "total": total,
        "by_type": [dict(row) for row in types],
        "by_color": [dict(row) for row in colors],
        "by_direction": [dict(row) for row in directions],
    }


@app.get("/api/analytics/timeseries")
async def timeseries(
    interval: Literal["hour", "day"] = "hour",
    since: datetime | None = None,
) -> dict:
    if since is None:
        start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    elif since.tzinfo is None or since.utcoffset() is None:
        start = since.replace(tzinfo=timezone.utc)
    else:
        start = since.astimezone(timezone.utc)
    rows = await database.pool.fetch(
        """
        SELECT date_trunc($1, crossed_at) AS bucket, COUNT(*) AS count
        FROM vehicle_events
        WHERE crossed_at >= $2
        GROUP BY bucket
        ORDER BY bucket
        """,
        interval,
        start,
    )
    return {"interval": interval, "points": [dict(row) for row in rows]}

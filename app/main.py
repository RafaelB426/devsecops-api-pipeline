from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import TelemetryEvent
from app.schemas import EventFilters, TelemetryCreate, TelemetryRead, TelemetrySummary

app = FastAPI(
    title="Cloud DevSecOps Microservice",
    version="1.0.0"
)

SessionDep = Annotated[Session, Depends(get_session)]
FiltersDep = Annotated[EventFilters, Depends()]


def build_conditions(filters: EventFilters) -> list[ColumnElement[bool]]:
    """Turn the filters that were provided into SQL WHERE conditions."""
    conditions = []
    if filters.service_name is not None:
        conditions.append(TelemetryEvent.service_name == filters.service_name)
    if filters.environment is not None:
        conditions.append(TelemetryEvent.environment == filters.environment)
    if filters.status_code is not None:
        conditions.append(TelemetryEvent.status_code == filters.status_code)
    if filters.since is not None:
        conditions.append(TelemetryEvent.created_at >= filters.since)
    if filters.until is not None:
        conditions.append(TelemetryEvent.created_at < filters.until)
    return conditions


@app.get("/health", status_code=200)
def health_check():
    return {"status": "healthy", "uptime": "operational"}


@app.post("/api/v1/telemetry", status_code=201, response_model=TelemetryRead)
def create_event(payload: TelemetryCreate, session: SessionDep):
    if not payload.service_name.strip():
        raise HTTPException(status_code=400, detail="service_name cannot be blank")
    event = TelemetryEvent(**payload.model_dump())
    session.add(event)
    session.commit()
    return event


@app.get("/api/v1/telemetry", response_model=list[TelemetryRead])
def list_events(
    filters: FiltersDep,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
):
    query = (
        select(TelemetryEvent)
        .where(*build_conditions(filters))
        .order_by(TelemetryEvent.created_at.desc(), TelemetryEvent.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return session.scalars(query).all()


@app.get("/api/v1/telemetry/summary", response_model=TelemetrySummary)
def summarize_events(filters: FiltersDep, session: SessionDep):
    latency = TelemetryEvent.latency_ms
    query = select(
        func.count(),
        func.count().filter(TelemetryEvent.status_code >= 500),
        func.avg(latency),
        func.percentile_cont(0.95).within_group(latency),
    ).select_from(TelemetryEvent).where(*build_conditions(filters))
    total, errors, average, p95 = session.execute(query).one()
    return TelemetrySummary(
        total_events=total,
        error_count=errors,
        error_rate=errors / total if total else None,
        avg_latency_ms=average,
        p95_latency_ms=p95,
    )

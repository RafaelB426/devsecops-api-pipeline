from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import TelemetryEvent
from app.schemas import TelemetryCreate, TelemetryRead

app = FastAPI(
    title="Cloud DevSecOps Microservice",
    version="1.0.0"
)

SessionDep = Annotated[Session, Depends(get_session)]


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

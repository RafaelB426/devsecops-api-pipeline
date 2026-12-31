from datetime import datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

# PostgreSQL text cannot contain NUL characters, so reject them up front.
ServiceName = Annotated[str, Field(min_length=2, max_length=50, pattern=r"^[^\x00]*$")]
Environment = Literal["development", "staging", "production"]
StatusCode = Annotated[int, Field(ge=100, le=599)]


class TelemetryCreate(BaseModel):
    service_name: ServiceName
    environment: Environment
    status_code: StatusCode
    latency_ms: int = Field(ge=0, le=3_600_000)  # at most one hour


class TelemetryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_name: str
    environment: Environment
    status_code: int
    latency_ms: int
    created_at: datetime


class EventFilters(BaseModel):
    service_name: ServiceName | None = None
    environment: Environment | None = None
    status_code: StatusCode | None = None
    since: AwareDatetime | None = None  # inclusive
    until: AwareDatetime | None = None  # exclusive


class TelemetrySummary(BaseModel):
    total_events: int
    error_count: int
    # None when no events match, because there is nothing to average.
    error_rate: float | None
    avg_latency_ms: float | None
    p95_latency_ms: float | None

import pytest
from sqlalchemy import select

from app.models import TelemetryEvent

URL = "/api/v1/telemetry"
VALID = {
    "service_name": "auth-service",
    "environment": "production",
    "status_code": 200,
    "latency_ms": 120,
}


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_valid_event_is_saved(client, session):
    response = client.post(URL, json=VALID)
    assert response.status_code == 201

    saved = session.scalars(select(TelemetryEvent)).one()
    assert saved.id == response.json()["id"]
    assert saved.created_at is not None
    for field, value in VALID.items():
        assert getattr(saved, field) == value


@pytest.mark.parametrize(
    "change",
    [
        {"service_name": ""},
        {"service_name": "   "},
        {"service_name": " a "},
        {"service_name": "a" * 51},
        {"service_name": "bad\x00name"},
        {"environment": "banana"},
        {"status_code": 99},
        {"status_code": 600},
        {"status_code": "200"},
        {"latency_ms": True},
        {"latency_ms": -1},
        {"latency_ms": 3_600_001},
        {"region": "ca-central-1"},
    ],
)
def test_invalid_event_is_rejected_and_not_saved(client, session, change):
    response = client.post(URL, json=VALID | change)
    assert response.status_code == 422
    assert session.scalars(select(TelemetryEvent)).all() == []


@pytest.mark.parametrize("field", ["status_code", "latency_ms"])
def test_new_fields_are_required(client, field):
    body = {k: v for k, v in VALID.items() if k != field}
    assert client.post(URL, json=body).status_code == 422


def test_spaces_around_service_name_are_removed(client):
    response = client.post(URL, json=VALID | {"service_name": "  auth  "})
    assert response.status_code == 201
    assert response.json()["service_name"] == "auth"

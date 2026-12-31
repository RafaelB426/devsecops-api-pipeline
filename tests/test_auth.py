import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.models import TelemetryEvent

URL = "/api/v1/telemetry"
EVENT = {
    "service_name": "auth-service",
    "environment": "production",
    "status_code": 200,
    "latency_ms": 120,
}
BAD_HEADERS = [{}, {"X-API-Key": ""}, {"X-API-Key": "wrong"}, {"X-API-Key": b"\xff"}]


@pytest.mark.parametrize("headers", BAD_HEADERS)
@pytest.mark.parametrize(
    ("method", "url"), [("POST", URL), ("GET", URL), ("GET", f"{URL}/summary")]
)
def test_missing_or_wrong_key_is_rejected(anonymous_client, session, method, url, headers):
    body = EVENT if method == "POST" else None
    response = anonymous_client.request(method, url, json=body, headers=headers)
    assert response.status_code == 401
    assert session.scalars(select(TelemetryEvent)).all() == []


def test_key_is_checked_before_the_event(anonymous_client):
    assert anonymous_client.post(URL, json={}).status_code == 401


def test_health_needs_no_key(anonymous_client):
    assert anonymous_client.get("/health").status_code == 200


@pytest.mark.parametrize("key", [None, "", "too-short"])
def test_app_refuses_to_start_without_a_usable_key(monkeypatch, key):
    if key is None:
        monkeypatch.delenv("API_KEY", raising=False)
    else:
        monkeypatch.setenv("API_KEY", key)
    with pytest.raises(RuntimeError, match="API_KEY"):
        with TestClient(app):
            pass

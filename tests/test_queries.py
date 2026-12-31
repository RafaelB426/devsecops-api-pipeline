from datetime import datetime, timedelta, timezone

import pytest

from app.models import TelemetryEvent

URL = "/api/v1/telemetry"
NOON = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


@pytest.fixture
def events(session):
    rows = [
        ("auth", "production", 200, 100),
        ("auth", "production", 500, 300),
        ("auth", "staging", 404, 200),
        ("billing", "production", 503, 1000),
    ]
    # One event per hour, starting at noon.
    session.add_all(
        TelemetryEvent(
            service_name=service,
            environment=environment,
            status_code=status,
            latency_ms=latency,
            created_at=NOON + timedelta(hours=hour),
        )
        for hour, (service, environment, status, latency) in enumerate(rows)
    )
    session.commit()


def latencies(response):
    assert response.status_code == 200
    return [event["latency_ms"] for event in response.json()]


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({}, [1000, 200, 300, 100]),  # newest first
        ({"service_name": "auth"}, [200, 300, 100]),
        ({"service_name": " auth "}, [200, 300, 100]),
        ({"environment": "staging"}, [200]),
        ({"status_code": 500}, [300]),
        ({"service_name": "auth", "environment": "production"}, [300, 100]),
        ({"since": "2026-01-01T14:00:00Z"}, [1000, 200]),  # inclusive
        ({"until": "2026-01-01T14:00:00Z"}, [300, 100]),  # exclusive
        ({"service_name": "missing"}, []),
        ({"service_name": "' OR 1=1 --"}, []),  # treated as text, not SQL
        ({"limit": 2}, [1000, 200]),
        ({"limit": 2, "offset": 2}, [300, 100]),
    ],
)
def test_list_filters(client, events, params, expected):
    assert latencies(client.get(URL, params=params)) == expected


@pytest.mark.parametrize(
    "params",
    [
        {"environment": "banana"},
        {"servce_name": "auth"},  # a typo must not return everything
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"service_name": "bad\x00name"},
        {"since": "2026-01-01T14:00:00"},  # no time zone
    ],
)
def test_invalid_filters_are_rejected(client, params):
    assert client.get(URL, params=params).status_code == 422


def test_summary(client, events):
    response = client.get(f"{URL}/summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_events": 4,
        "error_count": 2,  # 500 and 503, but not 404
        "error_rate": 0.5,
        "avg_latency_ms": 400.0,
        "p95_latency_ms": pytest.approx(895.0),
    }


def test_summary_uses_filters(client, events):
    summary = client.get(f"{URL}/summary", params={"service_name": "auth"}).json()
    assert summary["total_events"] == 3
    assert summary["error_rate"] == pytest.approx(1 / 3)
    assert summary["avg_latency_ms"] == 200.0


def test_summary_with_no_events(client):
    assert client.get(f"{URL}/summary").json() == {
        "total_events": 0,
        "error_count": 0,
        "error_rate": None,
        "avg_latency_ms": None,
        "p95_latency_ms": None,
    }


@pytest.mark.parametrize("params", [{"servce_name": "auth"}, {"limit": 5}])
def test_summary_rejects_unknown_filters(client, params):
    assert client.get(f"{URL}/summary", params=params).status_code == 422

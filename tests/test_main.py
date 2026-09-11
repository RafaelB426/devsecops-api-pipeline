from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_valid_telemetry():
    payload = {"service_name": "auth-service", "environment": "production"}
    response = client.post("/api/v1/telemetry", json=payload)
    assert response.status_code == 201
    assert response.json()["service"] == "auth-service"

def test_invalid_telemetry():
    payload = {"service_name": "", "environment": "production"}
    response = client.post("/api/v1/telemetry", json=payload)
    assert response.status_code == 400
from fastapi.testclient import TestClient

from app.main import app


def test_app_exposes_health_endpoint():
    client = TestClient(app)
    response = client.get("/monitoring/health")
    assert response.status_code == 200
    assert response.json()["status"] in {"ok", "degraded"}

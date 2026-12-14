import os
os.environ["SKIP_DB_INIT"] = "1"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_reject_empty_item():
    response = client.post("/api/items", json={"title": "   "})
    assert response.status_code == 400

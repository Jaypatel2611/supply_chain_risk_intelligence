# ml-service/tests/test_main_routes.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_returns_running_status():
    resp = client.get("/")
    assert resp.json() == {"status": "running"}

def test_health_mounted_under_api_v1_prefix():
    resp = client.get("/api/v1/health")
    assert resp.status_code != 404

def test_predict_mounted_flat_no_prefix():
    resp = client.post("/predict", json={"text": "test"})
    assert resp.status_code != 404  # would 404 if wrongly prefixed
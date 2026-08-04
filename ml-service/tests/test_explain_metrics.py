# ml-service/tests/test_explain_metrics.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)

def test_explain_returns_matched_keywords():
    with patch("app.routers.models.predictor") as mock_predictor:
        mock_predictor.predict.return_value = {
            "relevant": 1, "relevant_confidence": 0.93,
            "risk_type": "natural_disaster", "risk_type_confidence": 0.88,
            "method": "distilbert"
        }
        resp = client.post("/explain", json={"text": "Flood warning issued for Surat"})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "flood" in data["matched_keywords"]

def test_explain_no_keywords_matched_returns_empty_list():
    with patch("app.routers.models.predictor") as mock_predictor:
        mock_predictor.predict.return_value = {
            "relevant": 0, "relevant_confidence": 0.7,
            "risk_type": "other", "risk_type_confidence": 0.5,
            "method": "distilbert"
        }
        resp = client.post("/explain", json={"text": "Quarterly earnings report released"})
    assert resp.json()["data"]["matched_keywords"] == []

def test_metrics_returns_404_when_file_missing():
    resp = client.get("/metrics/nonexistent_model")
    assert resp.json()["success"] is False
    assert resp.json()["error"]["code"] == 404

def test_metrics_returns_data_when_file_exists(tmp_path, monkeypatch):
    fake_metrics = {"accuracy": 0.76, "macro_f1": 0.58}
    metrics_dir = tmp_path / "models" / "checkpoints"
    metrics_dir.mkdir(parents=True)
    (metrics_dir / "best_model_metrics.json").write_text('{"accuracy": 0.76, "macro_f1": 0.58}')
    monkeypatch.chdir(tmp_path)
    resp = client.get("/metrics/best_model")
    assert resp.json()["data"] == fake_metrics

def test_embed_returns_vector_when_model_loaded():
    with patch("app.routers.models.get_model") as mock_get:
        mock_embedder = MagicMock()
        mock_embedder.encode.return_value.tolist.return_value = [0.1, 0.2, 0.3]
        mock_get.return_value = mock_embedder
        resp = client.post("/embed", json={"text": "port strike"})
    assert resp.json()["data"]["dim"] == 3

def test_embed_returns_503_when_model_not_loaded():
    with patch("app.routers.models.get_model", return_value=None):
        resp = client.post("/embed", json={"text": "port strike"})
    assert resp.json()["success"] is False
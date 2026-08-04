# ml-service/app/routers/models.py
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
import spacy
from app.inference.predictor import predictor
from fastapi import APIRouter
from datetime import datetime
from app.pipelines.relevance_filter import SUPPLY_CHAIN_KEYWORDS
import re
from app.models import get_model
from pathlib import Path
import json
from datetime import datetime

CATEGORY_TO_KEYWORD_GROUP = {
    "natural_disaster": "natural_disasters",
    "port_congestion": "logistics",
    "labor_strike": "disruptions",
    "geopolitical": "geopolitical",
    "transport_delay": "logistics",
}

# router = APIRouter(prefix="/api/v1/models", tags=["models"])
router = APIRouter()

# Load spaCy model for NER (run: python -m spacy download en_core_web_sm)
nlp = spacy.load("en_core_web_sm")

class PredictRequest(BaseModel):
    text: str

# ==========================================
# 1. ML CLASSIFICATION ENDPOINT
# ==========================================
@router.post("/predict")
async def predict_text(request: PredictRequest):
    """DistilBERT relevance + risk_type classification."""
    result = predictor.predict(request.text)
    return {
        "success": True,
        "data": result,
        "timestamp": datetime.utcnow().isoformat()
    }

# ==========================================
# 2. NER (ENTITY EXTRACTION) ENDPOINT
# ==========================================
@router.post("/ner")
async def extract_entities(request: PredictRequest):
    """Extracts Locations (GPE/LOC) and Organizations (ORG) from text."""
    # Limit text size to prevent memory spikes on massive articles
    doc = nlp(request.text[:100000]) 
    
    entities = [
        {"text": ent.text, "type": ent.label_} 
        for ent in doc.ents 
        if ent.label_ in ["GPE", "ORG", "LOC"]
    ]
    
    return {
        "success": True,
        "data": entities
    }

@router.post("/explain")
async def explain_prediction(request: PredictRequest):
    result = predictor.predict(request.text)
    risk_type = result.get("risk_type", "other")
    text_lower = request.text.lower()

    group = CATEGORY_TO_KEYWORD_GROUP.get(risk_type)
    keywords = SUPPLY_CHAIN_KEYWORDS.get(group, []) if group else []
    matched = [kw for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", text_lower)]

    return {
        "success": True,
        "data": {**result, "matched_keywords": matched},
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/metrics/{model_id}")
async def get_model_metrics(model_id: str):
    metrics_path = Path(f"models/checkpoints/{model_id}_metrics.json")
    if not metrics_path.exists():
        return {
            "success": False,
            "error": {"type": "not_found", "code": 404, "message": f"No metrics for {model_id}"},
            "timestamp": datetime.utcnow().isoformat()
        }
    return {
        "success": True,
        "data": json.loads(metrics_path.read_text()),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/embed")
async def embed_text(request: PredictRequest):
    embedder = get_model("embedder")
    if embedder is None:
        return {
            "success": False,
            "error": {"type": "model_unavailable", "code": 503, "message": "Embedder not loaded"},
            "timestamp": datetime.utcnow().isoformat()
        }
    vector = embedder.encode(request.text).tolist()
    return {
        "success": True,
        "data": {"embedding": vector, "dim": len(vector)},
        "timestamp": datetime.utcnow().isoformat()
    }
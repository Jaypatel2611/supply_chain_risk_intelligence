# ml-service/app/routers/models.py
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from app.inference.predictor import predictor

router = APIRouter()

class PredictRequest(BaseModel):
    text: str

@router.post("/models/predict")
async def predict(request: PredictRequest):
    result = predictor.predict(request.text)
    return {
        "success": True,
        "data": result,
        "timestamp": datetime.utcnow().isoformat()
    }
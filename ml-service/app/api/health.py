from app.database import client
from fastapi import APIRouter
from app.models import get_model_status

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "scrip-ml",
        "models": get_model_status()
    }
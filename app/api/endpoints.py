import logging
from fastapi import APIRouter, Response, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.services.inference import inference_service

logger = logging.getLogger(__name__)
router = APIRouter()

class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)

class PredictResponse(BaseModel):
    prediction: str
    confidence: float

@router.get("/health")
async def health_check():
    return {"status": "ok"}

@router.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    logger.info("Processing prediction request", extra={"text_length": len(request.text)})
    try:
        result = inference_service.predict(request.text)
        return PredictResponse(**result)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

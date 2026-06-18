import logging
from fastapi import APIRouter, HTTPException
from app.schemas.responses import PredictRequest, PredictResponse, BlockedResponse
from app.services.inference import inference_service

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/predict", response_model=PredictResponse, responses={403: {"model": BlockedResponse, "description": "Blocked by security policy"}}, summary="Run ML Inference", description="Analyzes text and returns the prediction and confidence score. Protected by adversarial middleware.")
async def predict(request: PredictRequest):
    try:
        result = inference_service.predict(request.text)
        return PredictResponse(**result)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

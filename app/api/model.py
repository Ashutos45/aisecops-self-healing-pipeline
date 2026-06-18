from fastapi import APIRouter
from app.schemas.responses import ModelInfoResponse
from app.config.settings import settings
from app.services.inference import inference_service

router = APIRouter()

@router.get("/info", response_model=ModelInfoResponse, summary="Model Information", description="Returns information about the loaded HuggingFace model.")
async def get_model_info():
    return ModelInfoResponse(
        model_name=settings.MODEL_NAME,
        version="1.0.0",
        status="mocked" if inference_service.use_mock else "healthy",
        mock_mode=inference_service.use_mock
    )

@router.get("/version", summary="Model Version", description="Returns purely versioning metadata.")
async def get_model_version():
    return {"version": "1.0.0", "framework": "transformers"}

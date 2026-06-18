from fastapi import APIRouter
from app.schemas.responses import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse, summary="Basic API Health", description="Returns basic API liveness status.")
async def health_check():
    return HealthResponse(status="ok")

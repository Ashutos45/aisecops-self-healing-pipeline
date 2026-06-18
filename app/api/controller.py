from fastapi import APIRouter
from app.schemas.responses import ControllerStatusResponse
from app.config.settings import settings

router = APIRouter()

@router.get("/status", response_model=ControllerStatusResponse, summary="Controller Status", description="Returns the remediation controller's configuration thresholds and status.")
async def get_controller_status():
    return ControllerStatusResponse(
        status="running",
        isolation_threshold=settings.REMEDIATION_ISOLATE_THRESHOLD,
        rollback_threshold=settings.REMEDIATION_ROLLBACK_THRESHOLD,
        emergency_threshold=settings.REMEDIATION_EMERGENCY_THRESHOLD
    )

@router.get("/events", summary="Controller Events", description="Returns recent remediation actions taken by the controller.")
async def get_controller_events():
    return []

import time
from fastapi import APIRouter
from app.schemas.responses import SystemHealthResponse, SystemInfoResponse
from app.config.settings import settings

router = APIRouter()
START_TIME = time.time()

@router.get("/health", response_model=SystemHealthResponse, summary="Overall System Health", description="Returns health summary of all interconnected systems.")
async def get_system_health():
    from app.api.monitoring import get_monitoring_status
    status = await get_monitoring_status()
    return SystemHealthResponse(
        api="healthy",
        redis=status["redis"],
        controller=status["controller"],
        prometheus=status["prometheus"],
        grafana=status["grafana"]
    )

@router.get("/info", response_model=SystemInfoResponse, summary="System Info", description="Returns uptime and versioning metadata.")
async def get_system_info():
    uptime_seconds = time.time() - START_TIME
    return SystemInfoResponse(
        version=settings.VERSION,
        uptime=uptime_seconds,
        environment="production",
        deployment_mode="kubernetes"
    )

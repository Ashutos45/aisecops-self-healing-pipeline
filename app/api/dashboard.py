from fastapi import APIRouter
from app.schemas.responses import DashboardResponse
from app.monitoring.prometheus import get_metrics_summary

router = APIRouter()

@router.get("/dashboard", response_model=DashboardResponse, summary="Platform Dashboard", description="Main endpoint aggregating all platform observability metrics for the UI.")
async def get_dashboard():
    metrics = get_metrics_summary()
    
    from app.api.monitoring import get_monitoring_status
    status = await get_monitoring_status()
    
    from app.services.inference import inference_service
    
    return DashboardResponse(
        requests=metrics["total_requests"],
        attacks=metrics["attack_count"],
        blocked=metrics["blocked_requests"],
        latency=f"{metrics['average_latency_ms']:.2f}ms",
        controller_status=status["controller"],
        redis_status=status["redis"],
        model_status="mocked" if inference_service.use_mock else "healthy",
        prometheus_status=status["prometheus"],
        grafana_status=status["grafana"]
    )

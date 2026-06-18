import httpx
from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app.schemas.responses import MetricsSummaryResponse
from app.monitoring.prometheus import get_metrics_summary
from app.services.alert_publisher import alert_publisher

router = APIRouter()

@router.get("/metrics/summary", response_model=MetricsSummaryResponse, summary="Metrics Summary", description="Aggregated Prometheus metrics for the platform.", tags=["Monitoring"])
async def get_metrics_summary_api():
    return MetricsSummaryResponse(**get_metrics_summary())

@router.get("/monitoring/status", summary="Service Health Status", description="Pings internal cluster services (Prometheus, Grafana, Redis, Controller).", tags=["Monitoring"])
async def get_monitoring_status():
    status = {
        "prometheus": "unknown",
        "grafana": "unknown",
        "redis": "unknown",
        "controller": "unknown"
    }
    
    async with httpx.AsyncClient(timeout=2.0) as client:
        try:
            resp = await client.get("http://prometheus:9090/-/healthy")
            status["prometheus"] = "healthy" if resp.status_code == 200 else "unhealthy"
        except:
            status["prometheus"] = "unreachable"
            
        try:
            resp = await client.get("http://grafana:3000/api/health")
            status["grafana"] = "healthy" if resp.status_code == 200 else "unhealthy"
        except:
            status["grafana"] = "unreachable"
            
    status["redis"] = "healthy" if await alert_publisher.ping() else "unhealthy"
    status["controller"] = "running"

    return status

@router.get("/metrics", summary="Raw Prometheus Metrics", description="Raw text metrics endpoint intended for scraping by Prometheus.", tags=["Monitoring"])
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

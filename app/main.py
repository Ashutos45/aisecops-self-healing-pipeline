import time
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.config.settings import settings
from app.config.logger import setup_logging
from app.middleware.security import SecurityMiddleware
from app.middleware.metrics import MetricsMiddleware
from app.services.alert_publisher import alert_publisher

from app.api import (
    health,
    inference,
    security,
    model,
    controller,
    redis_api,
    monitoring,
    system,
    simulation,
    dashboard
)

setup_logging()
logger = logging.getLogger(__name__)

START_TIME = time.time()

tags_metadata = [
    {
        "name": "Health",
        "description": "Basic service health checks.",
    },
    {
        "name": "Inference",
        "description": "Core ML Model inference endpoints for predictions.",
    },
    {
        "name": "Security",
        "description": "Adversarial threat detection stats and recent attack events.",
    },
    {
        "name": "Model",
        "description": "Model metadata and status information.",
    },
    {
        "name": "Controller",
        "description": "Kubernetes remediation controller status and thresholds.",
    },
    {
        "name": "Redis",
        "description": "Redis stream connectivity and alerting statistics.",
    },
    {
        "name": "Monitoring",
        "description": "Platform observability, Prometheus metrics, and Grafana health.",
    },
    {
        "name": "Simulation",
        "description": "Trigger simulated attacks and traffic for demonstration purposes.",
    },
    {
        "name": "System",
        "description": "Overall platform health and versioning information.",
    },
    {
        "name": "Dashboard",
        "description": "Aggregated platform summary for the main UI dashboard.",
    }
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.PROJECT_NAME}...")
    yield
    logger.info("Shutting down...")
    await alert_publisher.close()

app = FastAPI(
    title="Secure Self-Healing AI Platform",
    description="""Enterprise-grade AI inference platform with automated GitOps self-healing, 
advanced threat detection, and comprehensive observability. 

Designed for mission-critical ML deployment with zero-trust network policies and active remediation.""",
    version=settings.VERSION,
    contact={
        "name": "AI SecOps Engineering",
        "email": "security@aisecops.com",
    },
    license_info={
        "name": "Proprietary Enterprise License",
    },
    openapi_tags=tags_metadata,
    lifespan=lifespan
)

app.add_middleware(SecurityMiddleware)
app.add_middleware(MetricsMiddleware)

app.include_router(health.router, tags=["Health"])
app.include_router(inference.router, tags=["Inference"])
app.include_router(security.router, prefix="/security", tags=["Security"])
app.include_router(model.router, prefix="/model", tags=["Model"])
app.include_router(controller.router, prefix="/controller", tags=["Controller"])
app.include_router(redis_api.router, prefix="/redis", tags=["Redis"])
app.include_router(monitoring.router, tags=["Monitoring"])
app.include_router(system.router, prefix="/system", tags=["System"])
app.include_router(simulation.router, prefix="/simulate", tags=["Simulation"])
app.include_router(dashboard.router, tags=["Dashboard"])

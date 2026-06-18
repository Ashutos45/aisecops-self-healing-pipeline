from fastapi import APIRouter
from typing import List, Dict, Any
from app.schemas.responses import SecurityStatsResponse
from app.monitoring.prometheus import get_metrics_summary
from app.services.alert_publisher import alert_publisher

router = APIRouter()

@router.get("/stats", response_model=SecurityStatsResponse, summary="Security Statistics", description="Returns current threat statistics and overall platform threat level.")
async def get_security_stats():
    metrics = get_metrics_summary()
    attacks = metrics["attack_count"]
    blocked = metrics["blocked_requests"]
    
    threat_level = "LOW"
    if attacks > 50:
        threat_level = "CRITICAL"
    elif attacks > 25:
        threat_level = "HIGH"
    elif attacks > 10:
        threat_level = "MEDIUM"
        
    return SecurityStatsResponse(
        attacks_detected=attacks,
        blocked_requests=blocked,
        average_threat_score=0.85 if attacks > 0 else 0.0,
        threat_level=threat_level
    )

@router.get("/attacks", summary="Recent Attacks", description="Fetches the 20 most recent attacks from the Redis stream.")
async def get_recent_attacks() -> list:
    return await alert_publisher.get_recent_attacks(20)

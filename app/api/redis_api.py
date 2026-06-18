from fastapi import APIRouter
from app.schemas.responses import RedisStatusResponse
from app.services.alert_publisher import alert_publisher

router = APIRouter()

@router.get("/status", response_model=RedisStatusResponse, summary="Redis Connection Status", description="Checks connectivity to the Redis instance.")
async def get_redis_status():
    connected = await alert_publisher.ping()
    return RedisStatusResponse(
        connected=connected,
        stream=alert_publisher.stream_name
    )

@router.get("/stats", summary="Redis Stream Stats", description="Returns underlying Redis stream metadata such as length and group info.")
async def get_redis_stats():
    return await alert_publisher.get_stats()

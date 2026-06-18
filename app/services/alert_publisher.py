import json
import logging
from datetime import datetime, timezone
import redis.asyncio as redis
from typing import Dict, List, Any

from app.config.settings import settings

logger = logging.getLogger(__name__)

class AlertPublisher:
    def __init__(self):
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            decode_responses=True
        )
        self.stream_name = "security_alerts"

    async def publish_alert(self, source_ip: str, payload: str, threat_score: float, attack_events: Dict[str, float]):
        try:
            alert_data = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source_ip": source_ip,
                "payload": payload,
                "threat_score": str(threat_score),
                "attack_events": json.dumps(attack_events)
            }
            await self.redis_client.xadd(self.stream_name, alert_data)
            logger.info("Published security alert", extra={"alert": alert_data})
        except Exception as e:
            logger.error(f"Failed to publish alert: {e}", extra={"error": str(e)})

    async def get_recent_attacks(self, count: int = 20) -> List[Dict[str, Any]]:
        try:
            results = await self.redis_client.xrevrange(self.stream_name, max='+', min='-', count=count)
            attacks = []
            for msg_id, data in results:
                data["id"] = msg_id
                if "attack_events" in data:
                    try:
                        data["attack_events"] = json.loads(data["attack_events"])
                    except:
                        pass
                attacks.append(data)
            return attacks
        except Exception as e:
            logger.error(f"Failed to fetch recent attacks: {e}")
            return []

    async def get_stats(self) -> Dict[str, Any]:
        try:
            info = await self.redis_client.xinfo_stream(self.stream_name)
            return info
        except Exception as e:
            logger.error(f"Failed to fetch stream stats: {e}")
            return {}
            
    async def ping(self) -> bool:
        try:
            return await self.redis_client.ping()
        except:
            return False

    async def close(self):
        await self.redis_client.aclose()

alert_publisher = AlertPublisher()

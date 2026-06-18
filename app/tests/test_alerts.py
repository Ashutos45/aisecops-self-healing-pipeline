import pytest
from unittest.mock import patch, AsyncMock
from app.services.alert_publisher import AlertPublisher

@pytest.mark.asyncio
async def test_publish_alert():
    with patch("redis.asyncio.Redis") as mock_redis_class:
        mock_redis = AsyncMock()
        mock_redis_class.return_value = mock_redis
        
        publisher = AlertPublisher()
        await publisher.publish_alert("127.0.0.1", "bad payload", 0.9, {"jailbreak": 0.9})
        
        mock_redis.xadd.assert_called_once()
        args, kwargs = mock_redis.xadd.call_args
        assert args[0] == "security_alerts"
        assert args[1]["source_ip"] == "127.0.0.1"

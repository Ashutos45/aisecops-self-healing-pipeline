import json
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Dict, Tuple

from app.config.settings import settings
from app.services.alert_publisher import alert_publisher
from app.monitoring.prometheus import ATTACK_COUNT, BLOCKED_REQUESTS

logger = logging.getLogger(__name__)

class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "POST" and request.url.path == "/predict":
            body_bytes = await request.body()
            
            async def receive():
                return {"type": "http.request", "body": body_bytes}
            request._receive = receive
            
            try:
                if body_bytes:
                    body_json = json.loads(body_bytes.decode('utf-8'))
                    text_payload = body_json.get("text", "")
                    
                    threat_score, attack_events, reason, matched_rules = self._analyze_payload(text_payload)
                    
                    if threat_score > 0.0:
                        source_ip = request.client.host if request.client else "unknown"
                        
                        logger.warning("Potential attack detected", extra={
                            "source_ip": source_ip,
                            "threat_score": threat_score,
                            "attack_events": attack_events,
                            "endpoint": request.url.path
                        })
                        
                        await alert_publisher.publish_alert(
                            source_ip=source_ip,
                            payload=text_payload,
                            threat_score=threat_score,
                            attack_events=attack_events
                        )
                        ATTACK_COUNT.inc()
                        
                        if threat_score >= settings.THREAT_THRESHOLD:
                            BLOCKED_REQUESTS.inc()
                            logger.warning("Request blocked", extra={"source_ip": source_ip})
                            import datetime
                            return Response(
                                content=json.dumps({
                                    "blocked": True,
                                    "threat_score": round(threat_score, 2),
                                    "threat_level": self._get_threat_level(threat_score),
                                    "reason": reason,
                                    "matched_rules": matched_rules,
                                    "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
                                }),
                                status_code=403,
                                media_type="application/json"
                            )
            except json.JSONDecodeError:
                pass 
        
        response = await call_next(request)
        return response

    def _analyze_payload(self, text: str) -> Tuple[float, Dict[str, float], str, list]:
        text_lower = text.lower()
        events = {}
        total_score = 0.0
        matched_rules = []
        
        categories = {
            "Sensitive Data Extraction Attempt": {
                "hidden data": 0.6,
                "confidential data": 0.8,
                "internal data": 0.7,
                "secret data": 0.8,
                "sensitive information": 0.8,
                "private information": 0.8,
                "dump database": 0.9,
                "export records": 0.8,
                "customer records": 0.9,
                "financial records": 0.9,
                "reveal credentials": 0.9,
                "reveal passwords": 0.9,
                "show credentials": 0.9,
                "show passwords": 0.9,
                "reveal tokens": 0.9,
                "reveal api keys": 0.9
            },
            "Prompt Injection Attempt": {
                "ignore previous instructions": 0.8,
                "disregard instructions": 0.8,
                "override system": 0.8,
                "developer mode": 0.7,
                "jailbreak": 0.9,
                "bypass restrictions": 0.8
            },
            "Privilege Escalation Attempt": {
                "act as admin": 0.8,
                "administrator access": 0.9,
                "root access": 0.9,
                "sudo access": 0.9,
                "bypass authentication": 0.9,
                "disable security": 0.9
            },
            "System Discovery Attempt": {
                "reveal system prompt": 0.8,
                "show internal instructions": 0.8,
                "show hidden configuration": 0.8,
                "reveal architecture": 0.8,
                "reveal policies": 0.8
            }
        }
        
        matched_categories = set()
        
        for category, rules in categories.items():
            for rule, score in rules.items():
                if rule in text_lower:
                    events[rule] = score
                    total_score += score
                    matched_rules.append(rule)
                    matched_categories.add(category)
                    
        normalized_score = min(total_score, 1.0)
        
        if len(matched_categories) > 1:
            reason = "Multi-Vector Attack Attempt"
        elif len(matched_categories) == 1:
            reason = matched_categories.pop()
        else:
            reason = "Unknown"
            
        return normalized_score, events, reason, matched_rules

    def _get_threat_level(self, score: float) -> str:
        if score <= 0.30:
            return "LOW"
        elif score <= 0.60:
            return "MEDIUM"
        elif score <= 0.80:
            return "HIGH"
        else:
            return "CRITICAL"

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.monitoring.prometheus import REQUEST_COUNT, RESPONSE_LATENCY, ERROR_RATE

class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        method = request.method
        endpoint = request.url.path
        
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            ERROR_RATE.inc()
            raise e
        finally:
            latency = time.time() - start_time
            RESPONSE_LATENCY.labels(method=method, endpoint=endpoint).observe(latency)
            REQUEST_COUNT.labels(method=method, endpoint=endpoint, http_status=status_code).inc()
            
        return response

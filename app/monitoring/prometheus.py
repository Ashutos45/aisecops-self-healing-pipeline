from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('request_count', 'Total number of requests', ['method', 'endpoint', 'http_status'])
ATTACK_COUNT = Counter('attack_count', 'Total number of detected attacks')
BLOCKED_REQUESTS = Counter('blocked_requests', 'Total number of requests blocked by security middleware')
ERROR_RATE = Counter('error_rate', 'Total number of internal errors')
RESPONSE_LATENCY = Histogram('response_latency_seconds', 'Response latency in seconds', ['method', 'endpoint'])

def get_metric_value(metric) -> float:
    try:
        if not metric._labelnames:
            return metric._value.get()
        return sum(m.get() for m in metric._metrics.values())
    except:
        return 0.0

def get_histogram_avg(histogram) -> float:
    try:
        total_sum = 0.0
        total_count = 0.0
        for child in histogram._metrics.values():
            total_sum += child._sum.get()
            total_count += child._count.get()
        if total_count > 0:
            return (total_sum / total_count) * 1000.0
        return 0.0
    except:
        return 0.0

def get_metrics_summary() -> dict:
    return {
        "total_requests": int(get_metric_value(REQUEST_COUNT)),
        "attack_count": int(get_metric_value(ATTACK_COUNT)),
        "blocked_requests": int(get_metric_value(BLOCKED_REQUESTS)),
        "error_count": int(get_metric_value(ERROR_RATE)),
        "average_latency_ms": get_histogram_avg(RESPONSE_LATENCY)
    }

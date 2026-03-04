from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from flask import Response, request
from time import perf_counter
from flask import g

REQUEST_COUNT = Counter("requests_total", "Total requests", ["method", "endpoint"])
REQUEST_LATENCY = Histogram("request_duration_seconds", "Request latency")


def setup_metrics(app):
    @app.before_request
    def before_request():
        g._start_time = perf_counter()

    @app.after_request
    def after_request(response):
        try:
            REQUEST_COUNT.labels(method=request.method, endpoint=request.endpoint or "unknown").inc()
            if hasattr(g, "_start_time"):
                REQUEST_LATENCY.observe(perf_counter() - g._start_time)
        finally:
            return response

    @app.route("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

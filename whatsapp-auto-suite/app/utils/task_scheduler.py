import os
from celery import Celery


def make_celery():
    broker = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    backend = os.getenv("CELERY_RESULT_BACKEND", broker)
    app = Celery("whatsapp_auto_suite", broker=broker, backend=backend)

    @app.task
    def ping():
        return "pong"

    return app

import os
import time
from celery import Celery

broker_url = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
backend_url = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0")

celery_app = Celery("orders_worker", broker=broker_url, backend=backend_url)


@celery_app.task
def process_order_task(order_id: str) -> str:
    time.sleep(2)
    message = f"Order {order_id} processed"
    print(message)
    return message

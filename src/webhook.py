import os
import requests
from src.config import WEBHOOK_URL


def send_to_webhook(data):
    webhook_url = WEBHOOK_URL or os.environ.get("WEBHOOK_URL")

    if not webhook_url:
        print("Webhook URL not configured. Skipping webhook.")
        return

    if not data:
        print("No data to send to webhook. Skipping.")
        return

    response = requests.post(
        webhook_url,
        json=data,
        timeout=30,
    )
    response.raise_for_status()
    print("Data sent to webhook successfully!")
"""Skyfall AI Pro - Telegram Notifications"""

import requests
import os


def send_telegram(message, bot_token=None, chat_id=None):
    """Send a message to Telegram. Returns (success, status)."""
    token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat = chat_id or os.getenv("TELEGRAM_CHAT_ID", "")

    if not token or not chat:
        return False, "No token/chat_id"

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat,
        "text": message,
        "parse_mode": "HTML",
        "disable_notification": False,
    }

    try:
        r = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            return True, "Sent"
        return False, f"HTTP {r.status_code}"
    except Exception as e:
        return False, str(e)
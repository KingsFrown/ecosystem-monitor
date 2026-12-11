"""Доставка оповещений: консоль + БД + (опционально) Telegram."""
import os

import requests

from .models import Alert
from .storage import Storage

ICON = {"warning": "⚠️", "critical": "🚨"}


def dispatch(db: Storage, ts: str, alerts: list[Alert]) -> None:
    for a in alerts:
        db.save_alert(ts, a)
        text = f"{ICON.get(a.level, '')} [{a.level.upper()}] {a.rule}: {a.message}"
        if a.file:
            text += f" — {a.file}"
        print(text)
        _telegram(text)


def _telegram(text: str) -> None:
    """Отправляет сообщение, если заданы TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID."""
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": text}, timeout=10)
    except requests.RequestException as exc:
        print(f"[alerts] Telegram недоступен: {exc}")

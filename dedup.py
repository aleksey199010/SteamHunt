"""Дедупликация постов через локальный JSON-файл (диск VPS постоянный)."""
import json
import os
import time

STORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posted_games.json")
TTL_SECONDS = 60 * 60 * 24 * 14  # 14 дней


def _load():
    if not os.path.exists(STORE_FILE):
        return {}
    with open(STORE_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def _save(data):
    with open(STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)


def _purge_expired(data):
    now = time.time()
    return {k: v for k, v in data.items() if now - v < TTL_SECONDS}


def already_posted(appid):
    data = _purge_expired(_load())
    return str(appid) in data


def mark_posted(appid):
    data = _purge_expired(_load())
    data[str(appid)] = time.time()
    _save(data)

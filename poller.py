"""Слушает нажатия кнопки переключения языка (RU/UZ/EN) под постами и
переводит сообщение прямо на месте, а также модерирует чат @SteamHuntUZ_chat:
удаляет рекламные ссылки/упоминания и мат, мьютит за флуд, приветствует новых
участников. Запускается как отдельный процесс, не мешает основному
планировщику (scheduler_service.py)."""

import logging
import time
from collections import defaultdict, deque

from dotenv import load_dotenv

from moderation import is_profanity, is_promo
from post_formatter import build_post
from steam_api import find_item
from telegram_client import (
    answer_callback_query,
    delete_message,
    edit_message_caption,
    edit_message_text,
    get_chat_administrators,
    get_updates,
    mute_member,
    send_message,
)

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("steamhunt-poller")

ADMIN_CACHE_TTL = 300  # секунд
_admin_cache = {"chat_id": None, "ids": set(), "ts": 0}

FLOOD_WINDOW = 10  # секунд
FLOOD_LIMIT = 5  # сообщений за окно
MUTE_SECONDS = 5 * 60
_message_times = defaultdict(deque)  # (chat_id, user_id) -> deque[timestamps]

WELCOME_TEXT = (
    "📋 <b>Правила чата SteamHunt</b>\n\n"
    "1️⃣ Обсуждаем игры — раздачи, скидки, что прошли, что ждём. Чат для геймеров, а не для рекламы.\n\n"
    "2️⃣ Без ссылок и рекламы — своих каналов, чужих каналов, товаров, услуг, \"заработка\". "
    "За это — автоудаление сообщения.\n\n"
    "3️⃣ Без мата и оскорблений — ни в адрес участников, ни в адрес разработчиков игр "
    "(даже если они это заслужили 😅).\n\n"
    "4️⃣ Без спама и флуда — не заваливай чат одним и тем же сообщением подряд. "
    "Бот мьютит за это автоматически.\n\n"
    "5️⃣ Уважай других — у всех разные вкусы в играх, это нормально. Спор — это нормально, "
    "переход на личности — нет.\n\n"
    "6️⃣ Английский, русский, узбекский — пиши как удобно, тут все свои 🌍\n\n"
    "Нарушения = удаление сообщения, повторные = мьют или бан.\n"
    "Хорошего гейминга! 🎮"
)


def handle_callback(callback_query):
    data = callback_query.get("data", "")
    parts = data.split("|")
    if len(parts) != 4 or parts[0] != "L":
        answer_callback_query(callback_query["id"])
        return

    _, lang, kind, appid = parts
    message = callback_query["message"]
    chat_id = message["chat"]["id"]
    message_id = message["message_id"]
    is_photo = "photo" in message

    item = find_item(appid, kind)
    if not item:
        answer_callback_query(callback_query["id"], text="Игра больше не найдена 😔")
        return

    text, _, keyboard = build_post(item, kind=kind, lang=lang)
    try:
        if is_photo:
            edit_message_caption(chat_id, message_id, text, reply_markup=keyboard)
        else:
            edit_message_text(chat_id, message_id, text, reply_markup=keyboard)
        answer_callback_query(callback_query["id"])
    except Exception:
        logger.exception("Не удалось отредактировать сообщение %s", message_id)
        answer_callback_query(callback_query["id"], text="Не получилось перевести 😕")


def _is_admin(chat_id, user_id):
    now = time.time()
    if _admin_cache["chat_id"] != chat_id or now - _admin_cache["ts"] > ADMIN_CACHE_TTL:
        try:
            admins = get_chat_administrators(chat_id)
            _admin_cache["chat_id"] = chat_id
            _admin_cache["ids"] = {a["user"]["id"] for a in admins}
            _admin_cache["ts"] = now
        except Exception:
            logger.exception("Не удалось получить список админов чата %s", chat_id)
            return True  # на ошибке не трогаем сообщение
    return user_id in _admin_cache["ids"]


def _check_flood(chat_id, user_id):
    now = time.time()
    times = _message_times[(chat_id, user_id)]
    times.append(now)
    while times and now - times[0] > FLOOD_WINDOW:
        times.popleft()
    return len(times) > FLOOD_LIMIT


def handle_new_members(message):
    chat_id = message["chat"]["id"]
    for member in message.get("new_chat_members", []):
        if member.get("is_bot"):
            continue
        name = member.get("first_name", "друг")
        send_message(chat_id, f"👋 Рады видеть тебя, {name}!\n\n{WELCOME_TEXT}", parse_mode="HTML")


def handle_message(message):
    chat = message.get("chat", {})
    if chat.get("type") not in ("group", "supergroup"):
        return
    chat_id = chat["id"]

    if message.get("new_chat_members"):
        handle_new_members(message)
        return

    sender = message.get("from", {})
    user_id = sender.get("id")
    if sender.get("is_bot") or user_id is None:
        return

    if _is_admin(chat_id, user_id):
        return

    text = message.get("text") or message.get("caption") or ""
    name = sender.get("first_name", "Участник")

    if is_promo(text):
        try:
            delete_message(chat_id, message["message_id"])
            send_message(chat_id, f"🚫 Сообщение от {name} удалено: ссылки/реклама запрещены в чате.")
            logger.info("Удалено промо-сообщение от %s (id=%s)", name, user_id)
        except Exception:
            logger.exception("Не удалось удалить промо-сообщение %s", message.get("message_id"))
        return

    if is_profanity(text):
        try:
            delete_message(chat_id, message["message_id"])
            send_message(chat_id, f"🚫 Сообщение от {name} удалено: мат запрещён в чате.")
            logger.info("Удалено сообщение с матом от %s (id=%s)", name, user_id)
        except Exception:
            logger.exception("Не удалось удалить сообщение с матом %s", message.get("message_id"))
        return

    if _check_flood(chat_id, user_id):
        try:
            mute_member(chat_id, user_id, int(time.time()) + MUTE_SECONDS)
            send_message(chat_id, f"🔇 {name} получил мьют на 5 минут за флуд.")
            logger.info("Замьючен за флуд: %s (id=%s)", name, user_id)
        except Exception:
            logger.exception("Не удалось замьютить %s", user_id)


def main():
    logger.info("Poller запущен: переключение языка + модерация (ссылки/мат/флуд) + приветствие")
    offset = None
    while True:
        try:
            updates = get_updates(offset=offset)
        except Exception:
            logger.exception("Ошибка getUpdates, повтор через секунду")
            continue

        for update in updates:
            offset = update["update_id"] + 1
            callback_query = update.get("callback_query")
            if callback_query:
                handle_callback(callback_query)
                continue
            message = update.get("message")
            if message:
                handle_message(message)


if __name__ == "__main__":
    main()

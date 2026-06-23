"""Одноразовая отправка одного тестового поста в канал, чтобы проверить права бота."""
from dotenv import load_dotenv

load_dotenv()

from post_formatter import build_post
from steam_api import get_specials
from telegram_client import send_post


def main():
    items = get_specials(min_discount=75)
    if not items:
        print("Нет скидок 75%+ для теста")
        return
    text, image, keyboard = build_post(items[0], kind="discount")
    result = send_post(text, image, reply_markup=keyboard)
    print("Отправлено:", result.get("result", {}).get("message_id"))


if __name__ == "__main__":
    main()

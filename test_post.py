"""Ручной тест: печатает посты в консоль без отправки в Telegram."""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from post_formatter import build_post
from steam_api import get_free_games, get_specials


def main():
    free_games = get_free_games()
    print(f"Найдено бесплатных игр: {len(free_games)}")
    for item in free_games[:3]:
        text, image, _ = build_post(item, kind="free")
        print(text)
        print("картинка:", image)
        print("---")

    discounts = get_specials(min_discount=75)
    print(f"\nНайдено скидок 75%+: {len(discounts)}")
    for item in discounts[:3]:
        text, image, _ = build_post(item, kind="discount")
        print(text)
        print("картинка:", image)
        print("---")


if __name__ == "__main__":
    main()

"""Благодарственные посты канала за круглые цифры подписчиков."""
import json
import os

STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "milestones_reached.json")

MILESTONES = [50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000]

THANKS_TEXTS = [
    "🎉 Нас уже <b>{n}</b>! Спасибо, что вы с нами — каждый новый подписчик мотивирует "
    "искать ещё больше раздач и скидок для вас 💙\n\n📢 @SteamHuntUZ",
    "🥳 <b>{n}</b> подписчиков! Огромное спасибо каждому — вы делаете это сообщество живым. "
    "Дальше будет ещё больше игр и приятных находок 🎮\n\n📢 @SteamHuntUZ",
    "❤️ Сегодня нас стало <b>{n}</b>! Спасибо, что выбрали SteamHunt — обещаем продолжать "
    "искать лучшие раздачи и скидки Steam для вас 🔥\n\n📢 @SteamHuntUZ",
]


def _load_reached():
    if not os.path.exists(STATE_FILE):
        return set()
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        try:
            return set(json.load(f))
        except json.JSONDecodeError:
            return set()


def _save_reached(reached):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(list(reached), f)


def next_unreached_milestone(member_count):
    """Возвращает наивысшую достигнутую, но ещё не объявленную веху, либо None."""
    reached = _load_reached()
    candidates = [m for m in MILESTONES if m <= member_count and m not in reached]
    if not candidates:
        return None
    return max(candidates)


def mark_reached(milestone):
    reached = _load_reached()
    reached.add(milestone)
    _save_reached(reached)

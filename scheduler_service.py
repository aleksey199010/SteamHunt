import logging
import os
import random

from apscheduler.schedulers.blocking import BlockingScheduler
from dotenv import load_dotenv

from dedup import already_posted, mark_posted
from milestones import THANKS_TEXTS, mark_reached, next_unreached_milestone
from post_formatter import build_digest, build_news_post, build_post
from steam_api import get_free_games, get_new_releases, get_specials, get_steam_news, get_top_sellers
from telegram_client import get_chat_member_count, send_poll, send_post

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("steamhunt")

# Вечные топы Steam (CS2, Dota 2) — всегда наверху чартов, не несут новизны
# для подписчиков, поэтому исключаем их из "популярных" постов и подборок.
EXCLUDED_APPIDS = {730, 570}


def _exclude_evergreens(items):
    return [item for item in items if item.get("id") not in EXCLUDED_APPIDS]


DIGEST_INTROS = [
    "🤔 <b>Хочешь поиграть, но не знаешь во что?</b>\nВот подборка на сегодня:",
    "👫 <b>Хочешь поиграть с другом, но не знаете во что?</b>\nВот несколько идей:",
    "🎲 <b>Не можешь выбрать игру?</b>\nЛови подборку:",
]


def _post_one(item, kind):
    appid = item["id"]
    if already_posted(appid):
        return None
    text, image, keyboard = build_post(item, kind=kind, lang="ru")
    send_post(text, image, reply_markup=keyboard)
    mark_posted(appid)
    logger.info("Опубликовано (%s): %s", kind, item.get("name"))
    return item.get("name")


def post_free_games(limit=3):
    for item in get_free_games():
        if limit <= 0:
            break
        if _post_one(item, "free"):
            limit -= 1


def post_popular_games(limit=1, pool_size=5):
    items = _exclude_evergreens(get_top_sellers())[:pool_size]
    random.shuffle(items)
    for item in items:
        if limit <= 0:
            break
        if _post_one(item, "popular"):
            limit -= 1


def post_new_releases(limit=1, pool_size=8):
    items = get_new_releases()[:pool_size]
    random.shuffle(items)
    for item in items:
        if limit <= 0:
            break
        if _post_one(item, "new"):
            limit -= 1


def post_top_discounts(min_discount=75, limit=2):
    items = get_specials(min_discount=min_discount)
    items.sort(key=lambda i: i.get("discount_percent", 0), reverse=True)
    for item in items:
        if limit <= 0:
            break
        if _post_one(item, "discount"):
            limit -= 1


def post_digest(limit=4):
    pool = _exclude_evergreens(get_top_sellers() + get_new_releases())[:20]
    if not pool:
        return
    sample = random.sample(pool, k=min(limit, len(pool)))
    intro = random.choice(DIGEST_INTROS)
    text = build_digest(sample, intro)
    send_post(text)
    logger.info("Опубликована подборка: %s", [g.get("name") for g in sample])


def post_steam_news(limit=1):
    for item in get_steam_news():
        gid = item.get("gid")
        if not gid or already_posted(f"news_{gid}"):
            continue
        text = build_news_post(item)
        send_post(text)
        mark_posted(f"news_{gid}")
        logger.info("Опубликована новость Steam: %s", item.get("title"))
        limit -= 1
        if limit <= 0:
            break


def check_subscriber_milestones():
    channel_id = os.environ["CHANNEL_ID"]
    count = get_chat_member_count(channel_id)
    if count is None:
        return
    milestone = next_unreached_milestone(count)
    if milestone is None:
        return
    text = random.choice(THANKS_TEXTS).format(n=milestone)
    send_post(text)
    mark_reached(milestone)
    logger.info("Объявлена веха подписчиков: %s", milestone)


def post_weekend_poll():
    pool = _exclude_evergreens(get_top_sellers() + get_new_releases())[:15]
    sample = random.sample(pool, k=min(4, len(pool))) if pool else []
    options = [g.get("name", "Без названия")[:90] for g in sample]
    options.append("Своё — пишу в комментариях 👇")

    send_poll("🎮 Во что играешь на этих выходных?", options)

    image = random.choice(sample).get("header_image") if sample else None
    send_post(
        "🔥 <b>Выходные на подходе!</b>\n\n"
        "Расскажи в комментариях, во что будешь играть — может, найдёшь напарника "
        "среди подписчиков 👫\n\n"
        "📢 @SteamHuntUZ",
        image,
    )
    logger.info("Опубликован субботний опрос")


def job_morning():
    post_free_games()
    post_popular_games()


def job_news():
    post_steam_news()
    check_subscriber_milestones()


def job_afternoon():
    post_new_releases()


def job_evening():
    post_top_discounts()


def job_night():
    post_digest()


def main():
    scheduler = BlockingScheduler(timezone="Asia/Tashkent")
    scheduler.add_job(job_morning, "cron", hour=10, minute=0, id="morning")
    scheduler.add_job(job_news, "interval", minutes=20, id="news")
    scheduler.add_job(job_afternoon, "cron", hour=13, minute=30, id="afternoon")
    scheduler.add_job(job_evening, "cron", hour=16, minute=0, id="evening")
    scheduler.add_job(job_night, "cron", hour=20, minute=0, id="night")
    scheduler.add_job(post_weekend_poll, "cron", day_of_week="sat", hour=12, minute=0, id="weekend_poll")

    logger.info(
        "SteamHunt запущен. Расписание (Asia/Tashkent): 10:00, 13:30, 16:00, 20:00, сб 12:00 опрос; "
        "новости Steam проверяются каждые 20 минут"
    )
    scheduler.start()


if __name__ == "__main__":
    main()

import requests

FEATURED_URL = "https://store.steampowered.com/api/featuredcategories/"
APPDETAILS_URL = "https://store.steampowered.com/api/appdetails"
STORE_PAGE_URL = "https://store.steampowered.com/app/{appid}/"
NEWS_URL = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v0002/"
STEAM_PLATFORM_APPID = 593110  # официальный канал новостей самого Steam (фесты, обновления клиента и т.п.)


def get_specials(country="ru", min_discount=0):
    """Возвращает список акционных позиций Steam (specials), отфильтрованных по скидке."""
    resp = requests.get(FEATURED_URL, params={"cc": country, "l": "russian"}, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    items = data.get("specials", {}).get("items", [])
    return [item for item in items if item.get("discount_percent", 0) >= min_discount]


def get_free_games(country="ru"):
    """Полностью бесплатные игры (скидка 100% или final_price == 0 на платной игре)."""
    items = get_specials(country=country, min_discount=0)
    return [item for item in items if item.get("final_price") == 0 and item.get("original_price", 0) > 0]


def _featured(country="ru"):
    resp = requests.get(FEATURED_URL, params={"cc": country, "l": "russian"}, timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_top_sellers(country="ru"):
    """Топ продаж Steam прямо сейчас (популярные игры)."""
    return _featured(country).get("top_sellers", {}).get("items", [])


def get_new_releases(country="ru"):
    """Свежие релизы Steam."""
    return _featured(country).get("new_releases", {}).get("items", [])


def get_app_details(appid, country="ru"):
    """Подробности по конкретной игре: жанры, рейтинг, описание."""
    resp = requests.get(
        APPDETAILS_URL,
        params={"appids": appid, "cc": country, "l": "english"},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    entry = data.get(str(appid), {})
    if not entry.get("success"):
        return None
    return entry.get("data")


def get_steam_news(count=5, max_length=400):
    """Новости самой платформы Steam: фесты, обновления клиента, изменения магазина."""
    resp = requests.get(
        NEWS_URL,
        params={"appid": STEAM_PLATFORM_APPID, "count": count, "maxlength": max_length, "format": "json"},
        timeout=15,
    )
    resp.raise_for_status()
    items = resp.json().get("appnews", {}).get("newsitems", [])
    # Патчноуты клиента малоинтересны подписчикам канала про игры — оставляем
    # только анонсы фестов/магазина (feed_type 1 без тега patchnotes).
    return [item for item in items if "patchnotes" not in (item.get("tags") or [])]


def store_url(appid):
    return STORE_PAGE_URL.format(appid=appid)




def header_image(details):
    return details.get("header_image") if details else None


def find_item(appid, kind, country="ru"):
    """Находит исходную карточку игры по appid среди текущих списков Steam.
    Если игра выпала из списка (изменился топ/акции) — собирает минимальную
    карточку из appdetails (price_overview), чтобы пост всё равно можно было перевести."""
    appid = int(appid)
    if kind in ("free", "discount"):
        pool = get_specials(country)
    elif kind == "popular":
        pool = get_top_sellers(country)
    elif kind == "new":
        pool = get_new_releases(country)
    else:
        pool = []

    for item in pool:
        if item.get("id") == appid:
            return item

    details = get_app_details(appid, country)
    if not details:
        return None
    price = details.get("price_overview") or {}
    return {
        "id": appid,
        "name": details.get("name", "Без названия"),
        "discounted": price.get("discount_percent", 0) > 0,
        "discount_percent": price.get("discount_percent", 0),
        "original_price": price.get("initial", 0),
        "final_price": price.get("final", price.get("initial", 0)),
        "header_image": details.get("header_image"),
    }

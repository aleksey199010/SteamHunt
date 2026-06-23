from localization import (
    COUNTRY_FOR_LANG,
    CURRENCY_SYMBOLS,
    DISCUSS_BUTTON,
    DISCUSS_URL,
    GENRE_TRANSLATIONS,
    LABELS,
    LANG_FLAGS,
    LANG_ORDER,
)
from steam_api import get_app_details, header_image, store_url
from translator import translate_text


def _translate_genre(name, lang):
    return GENRE_TRANSLATIONS.get(lang, {}).get(name, name)


def _genres_line(details, lang):
    genres = details.get("genres", [])
    names = [_translate_genre(g["description"], lang) for g in genres]
    return ", ".join(names) if names else LABELS[lang]["no_genre"]


def _rating_line(details, lang):
    metacritic = details.get("metacritic", {}).get("score")
    if not metacritic:
        return ""
    return f"{LABELS[lang]['rating_label']} {metacritic}/100\n"


def _description_line(details, lang):
    desc = translate_text(details.get("short_description", ""), target=lang)
    if not desc:
        return ""
    return f"📝 {desc}\n\n"


def _price_amounts(item, details, fallback_symbol):
    """Цена и символ валюты под конкретную страну Steam."""
    price_ov = (details or {}).get("price_overview") or {}
    if price_ov:
        original = price_ov.get("initial", 0) / 100
        final = price_ov.get("final", 0) / 100
        symbol = CURRENCY_SYMBOLS.get(price_ov.get("currency"), price_ov.get("currency", fallback_symbol))
    else:
        original = (item.get("original_price") or 0) / 100
        final = (item.get("final_price") or 0) / 100
        symbol = fallback_symbol
    return original, final, symbol


def _price_rows(original_ru, final_ru, original_us, final_us, show_arrow):
    if show_arrow:
        return (
            f"🔴 ₽ <s>{original_ru:.0f}</s> → 🟢 <b>{final_ru:.0f}</b>\n"
            f"🔴 $ <s>{original_us:.0f}</s> → 🟢 <b>{final_us:.0f}</b>"
        )
    return f"🟢 ₽ {final_ru:.0f}\n🟢 $ {final_us:.0f}"


def build_post(item, kind="free", lang="ru"):
    """kind: 'free' | 'discount' | 'popular' | 'new'. lang: 'ru' | 'uz' | 'en'.
    Возвращает (текст, url_картинки, inline_keyboard).
    Цена всегда показывается в двух валютах (₽ и $) независимо от выбранного языка текста."""
    L = LABELS[lang]
    appid = item["id"]
    details = get_app_details(appid, country=COUNTRY_FOR_LANG[lang]) or {}
    details_ru = details if lang == "ru" else (get_app_details(appid, country="ru") or {})
    details_us = details if lang != "ru" else (get_app_details(appid, country="us") or {})

    name = item.get("name", "Без названия")
    genres = _genres_line(details, lang)
    rating_line = _rating_line(details, lang)
    description_line = _description_line(details, lang)
    image = header_image(details) or item.get("header_image")

    original_ru, final_ru, _ = _price_amounts(item, details_ru, "₽")
    original_us, final_us, _ = _price_amounts(item, details_us, "$")

    if kind == "free":
        title = L["free_badge"]
        price_line = (
            f"{L['price_label']}\n"
            f"🔴 ₽ <s>{original_ru:.0f}</s> → 🟢 <b>{L['free_now']}</b>\n"
            f"🔴 $ <s>{original_us:.0f}</s> → 🟢 <b>{L['free_now']}</b>"
        )
    elif kind == "discount":
        discount = item.get("discount_percent", 0)
        title = L["discount_title"].format(d=discount)
        price_line = f"{L['price_label']}\n{_price_rows(original_ru, final_ru, original_us, final_us, True)}"
    else:
        title = L[f"{kind}_badge"]
        if item.get("discounted"):
            discount = item.get("discount_percent", 0)
            price_line = (
                f"{L['price_label']}\n"
                f"{_price_rows(original_ru, final_ru, original_us, final_us, True)} (−{discount}%)"
            )
        else:
            price_line = f"{L['price_label']}\n{_price_rows(original_ru, final_ru, original_us, final_us, False)}"

    text = (
        f"{title}\n\n"
        f"🔥 <b>{name}</b>\n"
        f"{rating_line}"
        f"{L['genre_label']} {genres}\n"
        f"{description_line}"
        f"{price_line}\n\n"
        f"🔗 <a href=\"{store_url(appid)}\">{L['grab_link']}</a>\n\n"
        f"{L['channel_tag']}"
    )
    keyboard = build_switch_keyboard(appid, kind, lang)
    return text, image, keyboard


def build_switch_keyboard(appid, kind, lang):
    lang_row = []
    for code in LANG_ORDER:
        text = f"• {LANG_FLAGS[code]} •" if code == lang else LANG_FLAGS[code]
        lang_row.append({"text": text, "callback_data": f"L|{code}|{kind}|{appid}"})
    discuss_row = [{"text": DISCUSS_BUTTON[lang], "url": DISCUSS_URL}]
    return {"inline_keyboard": [lang_row, discuss_row]}


def build_news_post(news_item):
    """Пост о новости платформы Steam (фест, обновление магазина и т.п.)."""
    title = translate_text(news_item.get("title", ""), target="ru", max_len=120)
    body = translate_text(news_item.get("contents", ""), target="ru", max_len=350)
    url = news_item.get("url", "https://store.steampowered.com/news/")
    text = (
        f"📰 <b>Новости Steam</b>\n\n"
        f"🔥 <b>{title}</b>\n\n"
        f"{body}\n\n"
        f"🔗 <a href=\"{url}\">Подробнее</a>\n\n"
        f"{LABELS['ru']['channel_tag']}"
    )
    return text


def build_digest(games, intro):
    """Пост-подборка из нескольких игр для тех, кто не знает, во что поиграть.
    games: список словарей вида {id, name, original_price, final_price, discount_percent}
    """
    lines = [f"{intro}\n"]
    for item in games:
        appid = item["id"]
        name = item.get("name", "Без названия")
        final_price = (item.get("final_price") or 0) / 100
        if final_price == 0:
            price = "бесплатно"
        else:
            price = f"{final_price:.0f}₽"
        lines.append(f"🎮 <b>{name}</b> — {price}\n   <a href=\"{store_url(appid)}\">Подробнее</a>")
    lines.append(f"\n{LABELS['ru']['channel_tag']}")
    return "\n".join(lines)

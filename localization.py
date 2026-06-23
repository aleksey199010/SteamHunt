LANG_ORDER = ["ru", "uz", "en"]

LANG_FLAGS = {"ru": "🇷🇺 RU", "uz": "🇺🇿 UZ", "en": "🇬🇧 EN"}

DISCUSS_URL = "https://t.me/SteamHuntUZ_chat"

# Страна Steam для запроса цены под каждый язык поста (валюта берётся из ответа Steam напрямую).
COUNTRY_FOR_LANG = {"ru": "ru", "uz": "uz", "en": "us"}

CURRENCY_SYMBOLS = {
    "RUB": "₽",
    "UZS": "сум",
    "USD": "$",
    "EUR": "€",
    "KZT": "₸",
}

DISCUSS_BUTTON = {
    "ru": "💬 Обсудить",
    "uz": "💬 Muhokama qilish",
    "en": "💬 Discuss",
}

LABELS = {
    "ru": {
        "free_badge": "🎮 <b>БЕСПЛАТНО в Steam!</b>",
        "popular_badge": "🏆 <b>Сейчас популярно в Steam</b>",
        "new_badge": "🆕 <b>Новинка в Steam</b>",
        "discount_title": "💥 <b>Скидка {d}% в Steam!</b>",
        "rating_label": "⭐️ <b>Оценка критиков:</b>",
        "genre_label": "🎯 <b>Жанр:</b>",
        "price_label": "💸 <b>Цена:</b>",
        "free_now": "БЕСПЛАТНО",
        "grab_link": "Забрать в Steam",
        "channel_tag": "📢 @SteamHuntUZ",
        "no_genre": "не указан",
    },
    "uz": {
        "free_badge": "🎮 <b>Steam'da BEPUL!</b>",
        "popular_badge": "🏆 <b>Hozir Steam'da mashhur</b>",
        "new_badge": "🆕 <b>Steam'da yangilik</b>",
        "discount_title": "💥 <b>Steam'da {d}% chegirma!</b>",
        "rating_label": "⭐️ <b>Tanqidchilar bahosi:</b>",
        "genre_label": "🎯 <b>Janr:</b>",
        "price_label": "💸 <b>Narxi:</b>",
        "free_now": "BEPUL",
        "grab_link": "Steam'da olish",
        "channel_tag": "📢 @SteamHuntUZ",
        "no_genre": "ko'rsatilmagan",
    },
    "en": {
        "free_badge": "🎮 <b>FREE on Steam!</b>",
        "popular_badge": "🏆 <b>Trending on Steam right now</b>",
        "new_badge": "🆕 <b>New on Steam</b>",
        "discount_title": "💥 <b>{d}% off on Steam!</b>",
        "rating_label": "⭐️ <b>Critic score:</b>",
        "genre_label": "🎯 <b>Genre:</b>",
        "price_label": "💸 <b>Price:</b>",
        "free_now": "FREE",
        "grab_link": "Get it on Steam",
        "channel_tag": "📢 @SteamHuntUZ",
        "no_genre": "not specified",
    },
}

GENRE_TRANSLATIONS = {
    "ru": {
        "Action": "Экшен",
        "Adventure": "Приключения",
        "RPG": "Ролевая",
        "Strategy": "Стратегия",
        "Simulation": "Симулятор",
        "Casual": "Казуальная",
        "Indie": "Инди",
        "Sports": "Спорт",
        "Racing": "Гонки",
        "Massively Multiplayer": "Многопользовательская",
        "Free to Play": "Free to Play",
        "Early Access": "Ранний доступ",
    },
    "uz": {
        "Action": "Jangari",
        "Adventure": "Sarguzasht",
        "RPG": "Rolli o'yin",
        "Strategy": "Strategiya",
        "Simulation": "Simulyator",
        "Casual": "Yengil o'yin",
        "Indie": "Indie",
        "Sports": "Sport",
        "Racing": "Poyga",
        "Massively Multiplayer": "Ko'p o'yinchili",
        "Free to Play": "Bepul o'ynash",
        "Early Access": "Erta kirish",
    },
    "en": {},
}

import re

DISCUSS_CHAT = "@SteamHuntUZ_chat"

LINK_PATTERN = re.compile(
    r"(https?://|www\.|t\.me/|telegram\.me/|@[a-zA-Z0-9_]{4,32})",
    re.IGNORECASE,
)

# Ссылку на собственный чат и упоминание самого канала разрешаем.
ALLOWED = re.compile(r"(t\.me/SteamHuntUZ_chat|@SteamHuntUZ\b)", re.IGNORECASE)


def is_promo(text):
    if not text:
        return False
    if ALLOWED.search(text):
        text = ALLOWED.sub("", text)
    return bool(LINK_PATTERN.search(text))


# --- Мат (с обходом транслита/замены символов) ---

_LEET_MAP = {
    "0": "о", "3": "е", "4": "а", "1": "и", "@": "а", "$": "с",
    "y": "у", "u": "у", "a": "а", "o": "о", "e": "е", "x": "х",
    "h": "х", "n": "н", "k": "к", "c": "с", "p": "р", "b": "б",
}

_STRIP_PATTERN = re.compile(r"[\s\*\-_\.,!?]")

PROFANITY_ROOTS = [
    "хуй", "хуе", "хуи", "хер",
    "пизд",
    "бляд", "бля",
    "ебат", "ебал", "ебан", "ебуч", "ебл",
    "мудак", "мудил",
    "пидор", "пидар",
    "гандон", "гондон",
    "долбоеб",
    "сука", "сук",
    "шлюх",
    "залуп",
    "сволоч",
]

_PROFANITY_PATTERN = re.compile("|".join(PROFANITY_ROOTS))


def _normalize(text):
    text = text.lower()
    text = _STRIP_PATTERN.sub("", text)
    text = "".join(_LEET_MAP.get(ch, ch) for ch in text)
    return text


def is_profanity(text):
    if not text:
        return False
    return bool(_PROFANITY_PATTERN.search(_normalize(text)))

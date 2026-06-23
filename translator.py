from deep_translator import GoogleTranslator


def translate_text(text, target="ru", max_len=200):
    if not text:
        return ""
    text = text.strip()
    if len(text) > max_len:
        text = text[:max_len].rsplit(" ", 1)[0] + "…"
    try:
        return GoogleTranslator(source="auto", target=target).translate(text)
    except Exception:
        return text


def translate_to_ru(text, max_len=200):
    return translate_text(text, target="ru", max_len=max_len)

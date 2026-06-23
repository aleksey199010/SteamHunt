import os

import requests

API_BASE = "https://api.telegram.org/bot{token}/{method}"


def _call(method, payload):
    token = os.environ["BOT_TOKEN"]
    url = API_BASE.format(token=token, method=method)
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()


def send_post(text, image_url=None, reply_markup=None):
    channel_id = os.environ["CHANNEL_ID"]
    if image_url:
        payload = {
            "chat_id": channel_id,
            "photo": image_url,
            "caption": text,
            "parse_mode": "HTML",
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return _call("sendPhoto", payload)

    payload = {
        "chat_id": channel_id,
        "text": text,
        "parse_mode": "HTML",
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return _call("sendMessage", payload)


def send_poll(question, options, is_anonymous=True, allows_multiple_answers=False):
    channel_id = os.environ["CHANNEL_ID"]
    return _call(
        "sendPoll",
        {
            "chat_id": channel_id,
            "question": question,
            "options": options,
            "is_anonymous": is_anonymous,
            "allows_multiple_answers": allows_multiple_answers,
        },
    )


def edit_message_caption(chat_id, message_id, caption, reply_markup=None):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "caption": caption,
        "parse_mode": "HTML",
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return _call("editMessageCaption", payload)


def edit_message_text(chat_id, message_id, text, reply_markup=None):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML",
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return _call("editMessageText", payload)


def answer_callback_query(callback_query_id, text=None):
    payload = {"callback_query_id": callback_query_id}
    if text:
        payload["text"] = text
    return _call("answerCallbackQuery", payload)


def get_updates(offset=None, timeout=30):
    token = os.environ["BOT_TOKEN"]
    url = API_BASE.format(token=token, method="getUpdates")
    params = {"timeout": timeout, "allowed_updates": ["callback_query", "message"]}
    if offset is not None:
        params["offset"] = offset
    resp = requests.get(url, params=params, timeout=timeout + 10)
    resp.raise_for_status()
    return resp.json().get("result", [])


def delete_message(chat_id, message_id):
    return _call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})


def send_message(chat_id, text, parse_mode=None):
    payload = {"chat_id": chat_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    return _call("sendMessage", payload)


def mute_member(chat_id, user_id, until_date):
    return _call(
        "restrictChatMember",
        {
            "chat_id": chat_id,
            "user_id": user_id,
            "permissions": {
                "can_send_messages": False,
                "can_send_media_messages": False,
                "can_send_other_messages": False,
            },
            "until_date": until_date,
        },
    )


def get_chat_member_count(chat_id):
    token = os.environ["BOT_TOKEN"]
    url = API_BASE.format(token=token, method="getChatMemberCount")
    resp = requests.get(url, params={"chat_id": chat_id}, timeout=15)
    resp.raise_for_status()
    return resp.json().get("result")


def get_chat_administrators(chat_id):
    token = os.environ["BOT_TOKEN"]
    url = API_BASE.format(token=token, method="getChatAdministrators")
    resp = requests.get(url, params={"chat_id": chat_id}, timeout=15)
    resp.raise_for_status()
    return resp.json().get("result", [])

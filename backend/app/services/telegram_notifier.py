import logging
from typing import Optional
import httpx

TELEGRAM_API = "https://api.telegram.org"
PUBLIC_API_BASE = "https://api.ixiera.online"


async def send_chat_action(bot_token: str, chat_id: str, action: str = "typing") -> None:
    token = (bot_token or "").strip()
    cid = (chat_id or "").strip()
    if not token or not cid:
        return
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            await client.post(
                f"{TELEGRAM_API}/bot{token}/sendChatAction",
                json={"chat_id": cid, "action": action},
            )
    except Exception:
        pass


async def send_telegram_message(
    bot_token: str,
    chat_id: str,
    text: str,
    reply_markup: Optional[dict] = None,
) -> tuple[bool, str, Optional[int]]:
    token = (bot_token or "").strip()
    cid = (chat_id or "").strip()
    if not token or not cid:
        return False, "Bot token atau Chat ID kosong", None

    url = f"{TELEGRAM_API}/bot{token}/sendMessage"
    payload: dict = {
        "chat_id": cid,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(url, json=payload)
            data = resp.json() if resp.content else {}
            if resp.status_code == 200 and data.get("ok"):
                msg_id = (data.get("result") or {}).get("message_id")
                return True, "OK", msg_id
            err = data.get("description") or f"HTTP {resp.status_code}"
            return False, err, None
    except Exception as e:
        logging.error(f"[Telegram Notify] Error: {e}")
        return False, str(e), None


async def edit_telegram_message(
    bot_token: str,
    chat_id: str,
    message_id: Optional[int],
    text: str,
    reply_markup: Optional[dict] = None,
) -> bool:
    token = (bot_token or "").strip()
    cid = (chat_id or "").strip()
    if not token or not cid or not message_id:
        return False

    payload: dict = {
        "chat_id": cid,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup is not None:
        payload["reply_markup"] = reply_markup

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(f"{TELEGRAM_API}/bot{token}/editMessageText", json=payload)
            data = resp.json() if resp.content else {}
            return resp.status_code == 200 and bool(data.get("ok"))
    except Exception:
        return False


async def answer_callback_query(bot_token: str, callback_query_id: str, text: str = "") -> None:
    token = (bot_token or "").strip()
    if not token or not callback_query_id:
        return
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            await client.post(
                f"{TELEGRAM_API}/bot{token}/answerCallbackQuery",
                json={"callback_query_id": callback_query_id, "text": text[:180]},
            )
    except Exception:
        pass


async def detect_telegram_chat_id(bot_token: str) -> dict:
    token = (bot_token or "").strip()
    if not token:
        raise ValueError("Masukkan Bot Token terlebih dahulu")

    async with httpx.AsyncClient(timeout=12.0) as client:
        me_resp = await client.get(f"{TELEGRAM_API}/bot{token}/getMe")
        me_data = me_resp.json() if me_resp.content else {}
        if me_resp.status_code != 200 or not me_data.get("ok"):
            raise ValueError(me_data.get("description") or "Bot Token tidak valid")

        bot_username = (me_data.get("result") or {}).get("username", "")
        await client.post(f"{TELEGRAM_API}/bot{token}/deleteWebhook", json={"drop_pending_updates": False})

        upd_resp = await client.get(f"{TELEGRAM_API}/bot{token}/getUpdates", params={"limit": 20})
        upd_data = upd_resp.json() if upd_resp.content else {}
        updates = upd_data.get("result") or []

        for item in reversed(updates):
            msg = item.get("message") or item.get("channel_post") or {}
            chat = msg.get("chat") or {}
            if chat.get("id"):
                return {
                    "chat_id": str(chat["id"]),
                    "chat_title": chat.get("username") or chat.get("first_name") or chat.get("title") or "Connected",
                    "bot_username": bot_username,
                }

        raise ValueError(
            f"Belum ada chat masuk ke @{bot_username}. Buka Telegram, kirim /start ke @{bot_username}, lalu klik Deteksi lagi."
        )


async def configure_telegram_webhook(bot_token: str, account_id: str, secret_token: str) -> tuple[bool, str]:
    token = (bot_token or "").strip()
    if not token:
        return False, "Token kosong"

    webhook_url = f"{PUBLIC_API_BASE}/api/v1/agent/telegram/webhook/{account_id}"
    payload = {
        "url": webhook_url,
        "secret_token": secret_token,
        "allowed_updates": ["message", "callback_query"],
        "drop_pending_updates": True,
    }
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(f"{TELEGRAM_API}/bot{token}/setWebhook", json=payload)
            data = resp.json() if resp.content else {}
            if resp.status_code == 200 and data.get("ok"):
                return True, webhook_url
            return False, data.get("description") or f"HTTP {resp.status_code}"
    except Exception as e:
        return False, str(e)

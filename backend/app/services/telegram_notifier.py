import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, List
import httpx

from app.services.rag import get_supabase

TELEGRAM_API = "https://api.telegram.org"
PUBLIC_API_BASE = "https://api.ixiera.online"
WIB = timezone(timedelta(hours=7))

DEFAULT_NOTIFICATION_RULES: List[Dict[str, Any]] = [
    {
        "event_key": "daily_dashboard_report",
        "is_enabled": False,
        "frequency": "daily_0800",
        "config_json": {},
    },
    {
        "event_key": "unreplied_comments",
        "is_enabled": False,
        "frequency": "hourly",
        "config_json": {"min_unreplied": 1},
    },
    {
        "event_key": "autopilot_summary",
        "is_enabled": True,
        "frequency": "realtime",
        "config_json": {},
    },
    {
        "event_key": "post_publish_status",
        "is_enabled": False,
        "frequency": "realtime",
        "config_json": {"notify_failed_only": True},
    },
    {
        "event_key": "low_token_alert",
        "is_enabled": False,
        "frequency": "realtime",
        "config_json": {"threshold": 5000},
    },
]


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

        found_chat = None
        for item in reversed(updates):
            msg = item.get("message") or item.get("channel_post") or item.get("my_chat_member") or {}
            chat = msg.get("chat") or {}
            if chat.get("id"):
                found_chat = {
                    "chat_id": str(chat["id"]),
                    "chat_title": chat.get("username") or chat.get("first_name") or chat.get("title") or "Connected",
                    "bot_username": bot_username,
                }
                break

        # Restore webhook jika token ini sudah terikat ke akun di database agar bot tidak putus
        try:
            db = get_supabase()
            ag_check = (
                db.schema("threads")
                .from_("ai_agents")
                .select("account_id, telegram_webhook_secret, telegram_chat_id")
                .eq("telegram_bot_token", token)
                .limit(1)
                .execute()
            )
            if ag_check.data:
                row = ag_check.data[0]
                acc_id = row.get("account_id")
                sec = row.get("telegram_webhook_secret") or ""
                if acc_id and (found_chat or row.get("telegram_chat_id")):
                    await configure_telegram_webhook(token, acc_id, sec)
        except Exception:
            pass

        if found_chat:
            return found_chat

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


def get_account_notification_rules(account_id: str) -> List[Dict[str, Any]]:
    db = get_supabase()
    try:
        res = (
            db.schema("threads")
            .from_("telegram_notification_rules")
            .select("event_key, is_enabled, frequency, config_json, last_sent_at")
            .eq("account_id", account_id)
            .execute()
        )
        rows = {r["event_key"]: r for r in (res.data or [])}
    except Exception:
        rows = {}

    merged: List[Dict[str, Any]] = []
    for item in DEFAULT_NOTIFICATION_RULES:
        key = item["event_key"]
        existing = rows.get(key)
        merged.append({
            "event_key": key,
            "is_enabled": bool(existing["is_enabled"]) if existing else item["is_enabled"],
            "frequency": existing.get("frequency") or item["frequency"] if existing else item["frequency"],
            "config_json": existing.get("config_json") if existing and isinstance(existing.get("config_json"), dict) else item["config_json"],
            "last_sent_at": existing.get("last_sent_at") if existing else None,
        })
    return merged


def upsert_notification_rules(account_id: str, rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    db = get_supabase()
    now_iso = datetime.now(timezone.utc).isoformat()
    valid_keys = {r["event_key"] for r in DEFAULT_NOTIFICATION_RULES}
    for r in rules:
        key = (r.get("event_key") or "").strip()
        if key not in valid_keys:
            continue
        db.schema("threads").from_("telegram_notification_rules").upsert(
            {
                "account_id": account_id,
                "event_key": key,
                "is_enabled": bool(r.get("is_enabled")),
                "frequency": r.get("frequency") or "realtime",
                "config_json": r.get("config_json") if isinstance(r.get("config_json"), dict) else {},
                "updated_at": now_iso,
            },
            on_conflict="account_id,event_key",
        ).execute()
    return get_account_notification_rules(account_id)


async def dispatch_account_notification(
    account_id: str,
    event_key: str,
    title: str,
    body_html: str,
    force: bool = False,
) -> dict:
    db = get_supabase()
    now_dt = datetime.now(timezone.utc)
    now_iso = now_dt.isoformat()

    ag_res = (
        db.schema("threads")
        .from_("ai_agents")
        .select("telegram_bot_token, telegram_chat_id")
        .eq("account_id", account_id)
        .limit(1)
        .execute()
    )
    ag = ag_res.data[0] if ag_res.data else {}
    bot_token = (ag.get("telegram_bot_token") or "").strip()
    chat_id = (ag.get("telegram_chat_id") or "").strip()

    if not bot_token or not chat_id:
        return {"sent": False, "reason": "Telegram belum terhubung"}

    rules = {r["event_key"]: r for r in get_account_notification_rules(account_id)}
    rule = rules.get(event_key, {"is_enabled": False})
    if not force and not rule.get("is_enabled"):
        return {"sent": False, "reason": "Aturan notifikasi nonaktif"}

    message_text = f"<b>{title}</b>\n\n{body_html}"
    ok, err, msg_id = await send_telegram_message(bot_token, chat_id, message_text)
    status = "sent" if ok else "failed"

    try:
        db.schema("threads").from_("telegram_notification_logs").insert({
            "account_id": account_id,
            "event_key": event_key,
            "status": status,
            "title": title[:200],
            "detail": "OK" if ok else str(err)[:400],
            "telegram_message_id": msg_id,
        }).execute()
        if ok:
            db.schema("threads").from_("telegram_notification_rules").upsert(
                {
                    "account_id": account_id,
                    "event_key": event_key,
                    "is_enabled": bool(rule.get("is_enabled", True)),
                    "frequency": rule.get("frequency") or "realtime",
                    "config_json": rule.get("config_json") or {},
                    "last_sent_at": now_iso,
                    "updated_at": now_iso,
                },
                on_conflict="account_id,event_key",
            ).execute()
    except Exception:
        pass

    return {"sent": ok, "reason": "OK" if ok else err, "message_id": msg_id}


async def send_daily_dashboard_report(account_id: str, force: bool = False) -> dict:
    db = get_supabase()
    now_dt = datetime.now(timezone.utc)
    day_ago_iso = (now_dt - timedelta(hours=24)).isoformat()

    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("username, credit_balance")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    acc = acc_res.data[0] if acc_res.data else {}
    username = acc.get("username") or "akun"
    balance = int(acc.get("credit_balance") or 0)

    q_res = (
        db.schema("threads")
        .from_("scheduled_posts")
        .select("id", count="exact")
        .eq("account_id", account_id)
        .eq("status", "scheduled")
        .execute()
    )
    queued_count = q_res.count or 0

    pub_res = (
        db.schema("threads")
        .from_("scheduled_posts")
        .select("id", count="exact")
        .eq("account_id", account_id)
        .eq("status", "published")
        .gte("created_at", day_ago_iso)
        .execute()
    )
    published_24h = pub_res.count or 0

    unrep_count = 0
    for tbl, col in [("comments", "replied"), ("inbox_comments", "is_replied")]:
        try:
            c_res = (
                db.schema("threads")
                .from_(tbl)
                .select("id", count="exact")
                .eq("account_id", account_id)
                .eq(col, False)
                .execute()
            )
            unrep_count = c_res.count or 0
            break
        except Exception:
            continue

    now_wib = now_dt.astimezone(WIB).strftime("%d %b %Y %H:%M WIB")
    body = (
        f"Akun: <b>@{username}</b>\n"
        f"Waktu: {now_wib}\n"
        f"• Terbit 24 jam terakhir: <b>{published_24h}</b> post\n"
        f"• Antrean terjadwal: <b>{queued_count}</b> post\n"
        f"• Komentar belum dibalas: <b>{unrep_count}</b> komentar\n"
        f"• Sisa saldo token: <b>{balance:,}</b>".replace(",", ".")
    )
    return await dispatch_account_notification(
        account_id=account_id,
        event_key="daily_dashboard_report",
        title="Laporan Harian Dashboard",
        body_html=body,
        force=force,
    )

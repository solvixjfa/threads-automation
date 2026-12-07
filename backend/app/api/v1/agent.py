import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel

from app.services.rag import get_supabase
from app.services.billing import BillingError
from app.services.telegram_notifier import (
    send_telegram_message,
    edit_telegram_message,
    answer_callback_query,
    detect_telegram_chat_id,
    configure_telegram_webhook,
)
from app.services.agent_runner import (
    execute_bulk_generate_and_schedule,
    generate_single_telegram_draft,
    get_max_bulk_for_account,
    format_tokens_id,
    BULK_LIMITS_BY_PLAN,
    WIB,
)

router = APIRouter()


class AgentConfigPayload(BaseModel):
    account_id: str
    is_active: bool = False
    niche_prompt: str = ""
    tone: str = "Edukasi & Insight Kasual"
    provider: str = "gemini"
    model_name: Optional[str] = None
    posts_per_day: int = 10
    active_start_hour: int = 7
    active_end_hour: int = 22
    min_buffer_posts: int = 5
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    telegram_notify_on_generate: bool = True


class DetectTelegramPayload(BaseModel):
    bot_token: str


class TestTelegramPayload(BaseModel):
    bot_token: str
    chat_id: str
    username: Optional[str] = ""


class BulkGeneratePayload(BaseModel):
    account_id: str
    topic: str
    count: int = 10
    tone: str = "Edukasi & Insight Kasual"
    schedule_mode: str = "daily_15"
    start_at: Optional[str] = None
    provider: Optional[str] = None
    model_name: Optional[str] = None


def _build_draft_keyboard(draft_id: str) -> dict:
    return {
        "inline_keyboard": [
            [{"text": "✅ Jadwalkan 1 Post", "callback_data": f"sched:{draft_id}"}],
            [
                {"text": "📦 Bulk 10 Post", "callback_data": f"bulk10:{draft_id}"},
                {"text": "🔄 Buat Ulang", "callback_data": f"regen:{draft_id}"},
            ],
        ]
    }


def _escape_html(text: str) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@router.get("/config/{account_id}")
async def get_agent_config(account_id: str):
    db = get_supabase()
    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, plan, role, credit_balance, ai_provider")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise HTTPException(status_code=404, detail="Account not found")

    acc = acc_res.data[0]
    max_bulk = get_max_bulk_for_account(acc.get("plan", "free"), acc.get("role", "user"))

    ag_res = db.schema("threads").from_("ai_agents").select("*").eq("account_id", account_id).limit(1).execute()
    logs_res = (
        db.schema("threads")
        .from_("agent_logs")
        .select("*")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(15)
        .execute()
    )
    jobs_res = (
        db.schema("threads")
        .from_("agent_jobs")
        .select("*")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(5)
        .execute()
    )

    return {
        "config": ag_res.data[0] if ag_res.data else None,
        "max_bulk": max_bulk,
        "credit_balance": int(acc.get("credit_balance") or 0),
        "tier_limits": BULK_LIMITS_BY_PLAN,
        "logs": logs_res.data or [],
        "jobs": jobs_res.data or [],
    }


@router.post("/config")
async def save_agent_config(payload: AgentConfigPayload):
    db = get_supabase()
    existing = db.schema("threads").from_("ai_agents").select("telegram_webhook_secret").eq("account_id", payload.account_id).limit(1).execute()
    secret = (existing.data[0].get("telegram_webhook_secret") if existing.data else None) or uuid.uuid4().hex

    bot_token = (payload.telegram_bot_token or "").strip() or None
    chat_id = (payload.telegram_chat_id or "").strip() or None

    row = {
        "account_id": payload.account_id,
        "is_active": payload.is_active,
        "niche_prompt": payload.niche_prompt.strip(),
        "tone": payload.tone,
        "provider": payload.provider,
        "model_name": payload.model_name or None,
        "posts_per_day": max(1, min(25, payload.posts_per_day)),
        "active_start_hour": max(0, min(23, payload.active_start_hour)),
        "active_end_hour": max(1, min(23, payload.active_end_hour)),
        "min_buffer_posts": max(1, min(30, payload.min_buffer_posts)),
        "telegram_bot_token": bot_token,
        "telegram_chat_id": chat_id,
        "telegram_webhook_secret": secret,
        "telegram_notify_on_generate": payload.telegram_notify_on_generate,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    res = db.schema("threads").from_("ai_agents").upsert(row, on_conflict="account_id").execute()

    webhook_ok = False
    webhook_info = ""
    if bot_token and chat_id:
        webhook_ok, webhook_info = await configure_telegram_webhook(bot_token, payload.account_id, secret)

    return {
        "status": "success",
        "config": res.data[0] if res.data else row,
        "webhook_connected": webhook_ok,
        "webhook_detail": webhook_info,
    }


@router.post("/telegram/detect")
async def telegram_detect(payload: DetectTelegramPayload):
    try:
        info = await detect_telegram_chat_id(payload.bot_token)
        return {"status": "success", **info}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/telegram/test")
async def telegram_test(payload: TestTelegramPayload):
    ok, msg = await send_telegram_message(
        payload.bot_token,
        payload.chat_id,
        (
            f"✅ <b>Koneksi Bot 2-Arah Berhasil!</b>\n"
            f"Ixiera AI Agent siap untuk <b>@{_escape_html(payload.username or 'Threads')}</b>.\n\n"
            f"💡 <b>Cara Pakai di Telegram:</b>\n"
            f"• Ketik topik/ide apa saja → langsung jadi draft + tombol Jadwalkan\n"
            f"• <code>/saldo</code> → cek sisa token & antrean\n"
            f"• <code>/autopilot on</code> atau <code>off</code> → kontrol autopilot"
        ),
    )
    if not ok:
        raise HTTPException(status_code=400, detail=f"Gagal kirim Telegram: {msg}")
    return {"status": "success", "message": "Pesan tes terkirim ke Telegram!"}


@router.post("/telegram/webhook/{account_id}")
async def telegram_webhook_handler(account_id: str, request: Request, background_tasks: BackgroundTasks):
    """Menerima pesan chat & klik tombol inline dari BYO Telegram Bot milik user."""
    db = get_supabase()
    ag_res = db.schema("threads").from_("ai_agents").select("*").eq("account_id", account_id).limit(1).execute()
    if not ag_res.data:
        return {"ok": True}

    ag = ag_res.data[0]
    bot_token = ag.get("telegram_bot_token")
    allowed_chat_id = str(ag.get("telegram_chat_id") or "").strip()
    expected_secret = ag.get("telegram_webhook_secret") or ""

    header_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if expected_secret and header_secret != expected_secret:
        return {"ok": False}

    if not bot_token or not allowed_chat_id:
        return {"ok": True}

    update = await request.json()

    # A. HANDLE KLIK TOMBOL INLINE (Jadwalkan 1 / Bulk 10 / Buat Ulang)
    cb = update.get("callback_query")
    if cb:
        cb_id = cb.get("id", "")
        from_chat = str(((cb.get("message") or {}).get("chat") or {}).get("id") or "")
        msg_id = (cb.get("message") or {}).get("message_id")
        data_str = cb.get("data") or ""

        if from_chat != allowed_chat_id:
            await answer_callback_query(bot_token, cb_id, "Akses ditolak.")
            return {"ok": True}

        if ":" not in data_str:
            await answer_callback_query(bot_token, cb_id)
            return {"ok": True}

        action, draft_id = data_str.split(":", 1)
        d_res = (
            db.schema("threads")
            .from_("agent_tg_drafts")
            .select("*")
            .eq("id", draft_id)
            .eq("account_id", account_id)
            .limit(1)
            .execute()
        )
        if not d_res.data:
            await answer_callback_query(bot_token, cb_id, "Draft sudah kedaluwarsa.")
            return {"ok": True}
        draft_row = d_res.data[0]

        if action == "sched":
            if draft_row.get("is_scheduled"):
                await answer_callback_query(bot_token, cb_id, "Sudah dijadwalkan sebelumnya.")
                return {"ok": True}

            now_utc = datetime.now(timezone.utc)
            latest_res = (
                db.schema("threads")
                .from_("scheduled_posts")
                .select("scheduled_for")
                .eq("account_id", account_id)
                .eq("status", "scheduled")
                .gte("scheduled_for", now_utc.isoformat())
                .order("scheduled_for", desc=True)
                .limit(1)
                .execute()
            )
            if latest_res.data and latest_res.data[0].get("scheduled_for"):
                last_dt = datetime.fromisoformat(latest_res.data[0]["scheduled_for"].replace("Z", "+00:00"))
                slot_dt = last_dt + timedelta(minutes=45)
            else:
                slot_dt = now_utc + timedelta(minutes=10)

            db.schema("threads").from_("scheduled_posts").insert({
                "account_id": account_id,
                "text": draft_row["draft_text"],
                "scheduled_for": slot_dt.isoformat(),
                "media": None,
                "status": "scheduled",
                "share_to_instagram": False,
                "parent_id": None,
                "sequence_number": 1,
                "idempotency_key": str(uuid.uuid4()),
            }).execute()

            db.schema("threads").from_("agent_tg_drafts").update({"is_scheduled": True}).eq("id", draft_id).execute()
            slot_wib = slot_dt.astimezone(WIB).strftime("%d %b %H:%M WIB")
            await answer_callback_query(bot_token, cb_id, f"Terjadwal: {slot_wib}")
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                msg_id,
                f"✅ <b>Terjadwal pada {slot_wib}</b>\n\n{_escape_html(draft_row['draft_text'])}",
                reply_markup={"inline_keyboard": [[{"text": "📦 Bulk 10 Post Topik Ini", "callback_data": f"bulk10:{draft_id}"}]]},
            )
            return {"ok": True}

        if action == "regen":
            await answer_callback_query(bot_token, cb_id, "Membuat variasi baru...")
            try:
                res_new = await generate_single_telegram_draft(account_id, draft_row["topic"])
                body = (
                    f"📝 <b>Draft Baru (Topik: {_escape_html(draft_row['topic'][:50])})</b>\n\n"
                    f"{_escape_html(res_new['draft_text'])}\n\n"
                    f"🪙 Terpakai: <b>{format_tokens_id(res_new['tokens_used'])}</b> | "
                    f"Sisa: <b>{format_tokens_id(res_new['remaining_tokens'])} Tokens</b>"
                )
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    body,
                    reply_markup=_build_draft_keyboard(res_new["draft_id"]),
                )
            except Exception as e:
                await send_telegram_message(bot_token, allowed_chat_id, f"⚠️ Gagal regenerate: {_escape_html(str(e))}")
            return {"ok": True}

        if action == "bulk10":
            await answer_callback_query(bot_token, cb_id, "Menjalankan Bulk 10 Post...")
            background_tasks.add_task(
                execute_bulk_generate_and_schedule,
                account_id=account_id,
                topic=draft_row["topic"],
                count=10,
                tone=ag.get("tone") or "Edukasi & Insight Kasual",
                schedule_mode="daily_15",
                provider=ag.get("provider") or "gemini",
                model_name=ag.get("model_name"),
                source_action="telegram_bulk_10",
            )
            await send_telegram_message(
                bot_token,
                allowed_chat_id,
                f"⏳ Sedang generate & jadwalkan <b>10 post</b> untuk topik <i>{_escape_html(draft_row['topic'][:60])}</i>...",
            )
            return {"ok": True}

        return {"ok": True}

    # B. HANDLE PESAN TEKS MASUK DARI USER
    msg = update.get("message")
    if not msg or not msg.get("text"):
        return {"ok": True}

    chat_id = str((msg.get("chat") or {}).get("id") or "")
    if chat_id != allowed_chat_id:
        # Abaikan pesan dari orang asing yang menemukan username bot
        return {"ok": True}

    text_in = msg["text"].strip()
    lower = text_in.lower()

    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("username, credit_balance, plan")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    acc = acc_res.data[0] if acc_res.data else {}
    bal_str = format_tokens_id(acc.get("credit_balance", 0))

    if lower in ("/start", "/help"):
        model_label = ag.get("model_name") or ag.get("provider") or "gemini"
        status_ap = "AKTIF ✅" if ag.get("is_active") else "NONAKTIF ⏸"
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            (
                f"🤖 <b>Ixiera AI Agent (@{_escape_html(acc.get('username') or 'account')})</b>\n"
                f"🪙 Sisa Saldo: <b>{bal_str} Tokens</b>\n"
                f"🧠 Model Aktif: <code>{_escape_html(model_label)}</code>\n"
                f"⚡ Autopilot: <b>{status_ap}</b> ({ag.get('posts_per_day', 10)} post/hari)\n\n"
                f"✍️ <b>Kirim topik/ide apa saja</b> di chat ini untuk langsung membuat draft + tombol jadwal otomatis.\n\n"
                f"Perintah cepat:\n"
                f"• <code>/saldo</code> — Cek token & antrean\n"
                f"• <code>/autopilot on</code> / <code>/autopilot off</code>"
            ),
        )
        return {"ok": True}

    if lower in ("/saldo", "/tokens", "/status"):
        q_res = (
            db.schema("threads")
            .from_("scheduled_posts")
            .select("id")
            .eq("account_id", account_id)
            .eq("status", "scheduled")
            .gte("scheduled_for", datetime.now(timezone.utc).isoformat())
            .execute()
        )
        q_count = len(q_res.data or [])
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            (
                f"📊 <b>Status Akun @{_escape_html(acc.get('username') or 'account')}</b>\n"
                f"🪙 Sisa Token: <b>{bal_str} Tokens</b>\n"
                f"📅 Antrean Terjadwal: <b>{q_count} post</b>\n"
                f"⚡ Autopilot: <b>{'AKTIF' if ag.get('is_active') else 'NONAKTIF'}</b>"
            ),
        )
        return {"ok": True}

    if lower in ("/autopilot on", "/autopilot off"):
        turn_on = lower.endswith("on")
        db.schema("threads").from_("ai_agents").update({
            "is_active": turn_on,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", ag["id"]).execute()
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            f"⚡ Autopilot berhasil diubah menjadi: <b>{'AKTIF ✅' if turn_on else 'NONAKTIF ⏸'}</b>",
        )
        return {"ok": True}

    # Semua pesan teks lain langsung diproses sebagai topik pembuatan post
    try:
        draft_res = await generate_single_telegram_draft(account_id, text_in)
        reply_text = (
            f"📝 <b>Draft Siap</b>\n\n"
            f"{_escape_html(draft_res['draft_text'])}\n\n"
            f"🪙 Terpakai: <b>{format_tokens_id(draft_res['tokens_used'])}</b> | "
            f"Sisa: <b>{format_tokens_id(draft_res['remaining_tokens'])} Tokens</b>"
        )
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            reply_text,
            reply_markup=_build_draft_keyboard(draft_res["draft_id"]),
        )
    except BillingError as be:
        await send_telegram_message(bot_token, allowed_chat_id, f"⚠️ {_escape_html(be.message)}")
    except Exception as e:
        await send_telegram_message(bot_token, allowed_chat_id, f"⚠️ Gagal membuat draft: {_escape_html(str(e))}")

    return {"ok": True}


@router.post("/bulk-generate")
async def bulk_generate_endpoint(payload: BulkGeneratePayload, background_tasks: BackgroundTasks):
    if not payload.topic.strip():
        raise HTTPException(status_code=400, detail="Topik wajib diisi")

    db = get_supabase()
    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("plan, role")
        .eq("id", payload.account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise HTTPException(status_code=404, detail="Account not found")

    max_bulk = get_max_bulk_for_account(acc_res.data[0].get("plan", "free"), acc_res.data[0].get("role", "user"))
    if payload.count > max_bulk:
        raise HTTPException(
            status_code=403,
            detail=f"Maksimal bulk untuk paketmu adalah {max_bulk} post. Upgrade paket untuk kapasitas lebih besar.",
        )

    if payload.count <= 10:
        try:
            result = await execute_bulk_generate_and_schedule(
                account_id=payload.account_id,
                topic=payload.topic.strip(),
                count=payload.count,
                tone=payload.tone,
                schedule_mode=payload.schedule_mode,
                start_at_iso=payload.start_at,
                provider=payload.provider,
                model_name=payload.model_name,
                source_action="bulk_generate",
            )
            return {"status": "completed", "mode": "sync", **result}
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    job_res = (
        db.schema("threads")
        .from_("agent_jobs")
        .insert({
            "account_id": payload.account_id,
            "topic": payload.topic.strip(),
            "total_requested": payload.count,
            "total_generated": 0,
            "status": "running",
        })
        .execute()
    )
    job_id = job_res.data[0]["id"] if job_res.data else None

    background_tasks.add_task(
        execute_bulk_generate_and_schedule,
        account_id=payload.account_id,
        topic=payload.topic.strip(),
        count=payload.count,
        tone=payload.tone,
        schedule_mode=payload.schedule_mode,
        start_at_iso=payload.start_at,
        provider=payload.provider,
        model_name=payload.model_name,
        job_id=job_id,
        source_action="bulk_generate",
    )

    return {
        "status": "running",
        "mode": "background",
        "job_id": job_id,
        "message": f"Memproses {payload.count} post secara bertahap. Pantau progress atau notif Telegram.",
    }

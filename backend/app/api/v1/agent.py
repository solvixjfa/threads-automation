import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Depends
from app.core.auth import verify_user
from pydantic import BaseModel

from app.services.rag import get_supabase
from app.services.billing import BillingError
from app.services.telegram_notifier import (
    send_chat_action,
    send_telegram_message,
    edit_telegram_message,
    answer_callback_query,
    detect_telegram_chat_id,
    configure_telegram_webhook,
)
from app.services.agent_runner import (
    execute_bulk_generate_and_schedule,
    generate_single_telegram_draft,
    process_telegram_assistant_message,
    get_max_bulk_for_account,
    format_tokens_id,
    BULK_LIMITS_BY_PLAN,
    TOKEN_MODE_PRESETS,
    WIB,
)

router = APIRouter()


class AgentConfigPayload(BaseModel):
    account_id: str
    post_format: Optional[str] = "auto"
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
    bot_custom_prompt: str = ""
    bot_token_mode: str = "hemat"
    bot_max_output_tokens: int = 350
    bot_use_rag: bool = False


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
    post_format: str = "auto"


def _escape_html(text: str) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _build_draft_keyboard(draft_id: str) -> dict:
    return {
        "inline_keyboard": [
            [{"text": "✅ Jadwalkan 1 Post", "callback_data": f"sched:{draft_id}"}],
            [
                {"text": "📦 Bulk 10 Post", "callback_data": f"bulk10:{draft_id}"},
                {"text": "🔄 Buat Ulang", "callback_data": f"regen:{draft_id}"},
            ],
            [{"text": "☰ Menu Utama", "callback_data": "menu:home"}],
        ]
    }


def _build_main_menu_keyboard(is_autopilot: bool) -> dict:
    return {
        "inline_keyboard": [
            [
                {"text": "🔄 Ganti Akun Threads", "callback_data": "menu:accounts"},
                {"text": "📅 Cek Antrean", "callback_data": "menu:queue"},
            ],
            [
                {"text": "🎛 Mode Token (Hemat/Boros)", "callback_data": "menu:token_mode"},
                {"text": f"⚡ Autopilot: {'OFF' if is_autopilot else 'ON'}", "callback_data": "menu:toggle_ap"},
            ],
            [{"text": "🪙 Status & Saldo", "callback_data": "menu:status"}],
        ]
    }


def _get_user_accounts(db, root_account_id: str) -> List[dict]:
    root_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, user_id, username, credit_balance, plan")
        .eq("id", root_account_id)
        .limit(1)
        .execute()
    )
    if not root_res.data:
        return []
    user_id = root_res.data[0].get("user_id")
    if not user_id:
        return root_res.data
    all_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, user_id, username, credit_balance, plan")
        .eq("user_id", user_id)
        .order("created_at", desc=False)
        .execute()
    )
    return all_res.data or root_res.data


@router.get("/config/{account_id}", dependencies=[Depends(verify_user)])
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


@router.post("/config", dependencies=[Depends(verify_user)])
async def save_agent_config(payload: AgentConfigPayload):
    db = get_supabase()
    existing = db.schema("threads").from_("ai_agents").select("telegram_webhook_secret").eq("account_id", payload.account_id).limit(1).execute()
    secret = (existing.data[0].get("telegram_webhook_secret") if existing.data else None) or uuid.uuid4().hex

    bot_token = (payload.telegram_bot_token or "").strip() or None
    chat_id = (payload.telegram_chat_id or "").strip() or None

    mode = (payload.bot_token_mode or "hemat").lower()
    if mode not in ("hemat", "seimbang", "maksimal", "custom"):
        mode = "hemat"
    max_tok = max(150, min(4000, int(payload.bot_max_output_tokens or 350)))

    row = {
        "account_id": payload.account_id,
        "is_active": payload.is_active,
        "niche_prompt": payload.niche_prompt.strip(),
        "post_format": (payload.post_format or "auto") if (payload.post_format in ("auto", "single", "thread")) else "auto",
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
        "bot_custom_prompt": (payload.bot_custom_prompt or "").strip(),
        "bot_token_mode": mode,
        "bot_max_output_tokens": max_tok,
        "bot_use_rag": bool(payload.bot_use_rag),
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


@router.post("/telegram/detect", dependencies=[Depends(verify_user)])
@router.post("/telegram/detect-chat-id", dependencies=[Depends(verify_user)])
async def telegram_detect(payload: DetectTelegramPayload):
    try:
        info = await detect_telegram_chat_id(payload.bot_token)
        return {"status": "success", **info}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/telegram/test", dependencies=[Depends(verify_user)])
async def telegram_test(payload: TestTelegramPayload):
    ok, msg, _ = await send_telegram_message(
        payload.bot_token,
        payload.chat_id,
        (
            f"Hai! 👋 Asisten Ixiera untuk <b>@{_escape_html(payload.username or 'Threads')}</b> sudah aktif.\n\n"
            f"Kamu bisa chat santai buat diskusi ide, tanya status, ganti akun Threads, atau minta langsung buatin draft post.\n"
            f"Ketik <code>/menu</code> kapan saja buat buka tombol cepat."
        ),
        reply_markup=_build_main_menu_keyboard(False),
    )
    if not ok:
        raise HTTPException(status_code=400, detail=f"Gagal kirim Telegram: {msg}")
    return {"status": "success", "message": "Pesan tes terkirim ke Telegram!"}


@router.post("/telegram/webhook/{account_id}")
async def telegram_webhook_handler(account_id: str, request: Request, background_tasks: BackgroundTasks):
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

    user_accounts = _get_user_accounts(db, account_id)
    valid_ids = {a["id"] for a in user_accounts}
    active_acc_id = ag.get("active_target_account_id") if ag.get("active_target_account_id") in valid_ids else account_id
    active_acc = next((a for a in user_accounts if a["id"] == active_acc_id), None) or {
        "id": active_acc_id,
        "username": "account",
        "credit_balance": 0,
    }

    update = await request.json()

    # A. HANDLE KLIK TOMBOL INLINE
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

        action, param = data_str.split(":", 1)

        # --- MENU ACTIONS ---
        if action == "menu":
            if param == "home":
                await answer_callback_query(bot_token, cb_id)
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    (
                        f"☰ <b>Menu Asisten Ixiera</b>\n"
                        f"👤 Akun aktif: <b>@{_escape_html(active_acc.get('username') or 'account')}</b>\n"
                        f"🪙 Saldo: <b>{format_tokens_id(active_acc.get('credit_balance', 0))} Tokens</b>\n"
                        f"🎛 Mode Token: <b>{(ag.get('bot_token_mode') or 'hemat').upper()}</b> ({ag.get('bot_max_output_tokens', 350)} max)\n\n"
                        f"Pilih menu di bawah atau langsung ketik pesan:"
                    ),
                    reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
                )
                return {"ok": True}

            if param == "accounts":
                await answer_callback_query(bot_token, cb_id)
                if len(user_accounts) <= 1:
                    await edit_telegram_message(
                        bot_token,
                        allowed_chat_id,
                        msg_id,
                        f"Saat ini baru ada 1 akun terhubung (<b>@{_escape_html(active_acc.get('username') or 'account')}</b>). Tambahkan akun Threads lain di dashboard web kalau mau kelola multi-akun.",
                        reply_markup={"inline_keyboard": [[{"text": "← Kembali ke Menu", "callback_data": "menu:home"}]]},
                    )
                    return {"ok": True}

                kb_rows = []
                for a in user_accounts:
                    is_curr = a["id"] == active_acc_id
                    label = f"{'✅ ' if is_curr else '👤 '}@{a.get('username')} ({format_tokens_id(a.get('credit_balance', 0))} tok)"
                    kb_rows.append([{"text": label, "callback_data": f"swacc:{a['id']}"}])
                kb_rows.append([{"text": "← Kembali ke Menu", "callback_data": "menu:home"}])

                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    "🔄 <b>Pilih Akun Threads Aktif:</b>\nSemua draft & jadwal berikutnya akan masuk ke akun yang kamu pilih.",
                    reply_markup={"inline_keyboard": kb_rows},
                )
                return {"ok": True}

            if param == "queue":
                await answer_callback_query(bot_token, cb_id)
                q_res = (
                    db.schema("threads")
                    .from_("scheduled_posts")
                    .select("text, scheduled_for")
                    .eq("account_id", active_acc_id)
                    .eq("status", "scheduled")
                    .gte("scheduled_for", datetime.now(timezone.utc).isoformat())
                    .order("scheduled_for", desc=False)
                    .limit(5)
                    .execute()
                )
                items = q_res.data or []
                if not items:
                    body = f"📭 Antrean untuk <b>@{_escape_html(active_acc.get('username') or 'account')}</b> masih kosong."
                else:
                    lines = [f"📅 <b>5 Jadwal Terdekat (@{_escape_html(active_acc.get('username') or 'account')}):</b>\n"]
                    for idx, it in enumerate(items, 1):
                        dt_wib = datetime.fromisoformat(it["scheduled_for"].replace("Z", "+00:00")).astimezone(WIB).strftime("%d %b %H:%M")
                        snip = _escape_html((it.get("text") or "")[:65].replace("\n", " "))
                        lines.append(f"{idx}. <b>{dt_wib} WIB</b> — {snip}...")
                    body = "\n".join(lines)
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    body,
                    reply_markup={"inline_keyboard": [[{"text": "← Kembali ke Menu", "callback_data": "menu:home"}]]},
                )
                return {"ok": True}

            if param == "token_mode":
                await answer_callback_query(bot_token, cb_id)
                curr_m = (ag.get("bot_token_mode") or "hemat").lower()
                kb = {
                    "inline_keyboard": [
                        [{"text": f"{'✅ ' if curr_m == 'hemat' else ''}🍃 Hemat (~200-350 tok, tanpa RAG)", "callback_data": "setmode:hemat"}],
                        [{"text": f"{'✅ ' if curr_m == 'seimbang' else ''}⚖️ Seimbang (~500-700 tok, 1 RAG)", "callback_data": "setmode:seimbang"}],
                        [{"text": f"{'✅ ' if curr_m == 'maksimal' else ''}🚀 Maksimal (~1.500+ tok, Full RAG)", "callback_data": "setmode:maksimal"}],
                        [{"text": "← Kembali ke Menu", "callback_data": "menu:home"}],
                    ]
                }
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    "🎛 <b>Pilih Mode Pemakaian Token Bot:</b>\nAtur seberapa hemat atau detail balasan asisten di Telegram.",
                    reply_markup=kb,
                )
                return {"ok": True}

            if param == "toggle_ap":
                new_state = not bool(ag.get("is_active"))
                db.schema("threads").from_("ai_agents").update({
                    "is_active": new_state,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }).eq("id", ag["id"]).execute()
                await answer_callback_query(bot_token, cb_id, f"Autopilot {'AKTIF' if new_state else 'OFF'}")
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    f"⚡ Autopilot sekarang <b>{'AKTIF ✅' if new_state else 'NONAKTIF ⏸'}</b>.",
                    reply_markup=_build_main_menu_keyboard(new_state),
                )
                return {"ok": True}

            if param == "status":
                await answer_callback_query(bot_token, cb_id)
                q_res = (
                    db.schema("threads")
                    .from_("scheduled_posts")
                    .select("id")
                    .eq("account_id", active_acc_id)
                    .eq("status", "scheduled")
                    .gte("scheduled_for", datetime.now(timezone.utc).isoformat())
                    .execute()
                )
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    msg_id,
                    (
                        f"📊 <b>Status Akun @{_escape_html(active_acc.get('username') or 'account')}</b>\n"
                        f"🪙 Sisa Token: <b>{format_tokens_id(active_acc.get('credit_balance', 0))} Tokens</b>\n"
                        f"📅 Antrean Aktif: <b>{len(q_res.data or [])} post</b>\n"
                        f"🎛 Mode Bot: <b>{(ag.get('bot_token_mode') or 'hemat').upper()}</b> ({ag.get('bot_max_output_tokens', 350)} max tok)\n"
                        f"⚡ Autopilot: <b>{'AKTIF' if ag.get('is_active') else 'NONAKTIF'}</b>"
                    ),
                    reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
                )
                return {"ok": True}

        # --- SWITCH ACCOUNT ---
        if action == "swacc":
            if param not in valid_ids:
                await answer_callback_query(bot_token, cb_id, "Akun tidak valid.")
                return {"ok": True}
            db.schema("threads").from_("ai_agents").update({
                "active_target_account_id": param,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", ag["id"]).execute()
            chosen = next((a for a in user_accounts if a["id"] == param), active_acc)
            await answer_callback_query(bot_token, cb_id, f"Pindah ke @{chosen.get('username')}")
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                msg_id,
                f"✅ Siap! Sekarang kita pakai akun <b>@{_escape_html(chosen.get('username') or 'account')}</b> (Saldo: <b>{format_tokens_id(chosen.get('credit_balance', 0))} Tokens</b>).",
                reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
            )
            return {"ok": True}

        # --- SET TOKEN MODE ---
        if action == "setmode":
            preset = TOKEN_MODE_PRESETS.get(param, TOKEN_MODE_PRESETS["hemat"])
            db.schema("threads").from_("ai_agents").update({
                "bot_token_mode": param,
                "bot_max_output_tokens": preset["max_output_tokens"],
                "bot_use_rag": preset["use_rag"],
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", ag["id"]).execute()
            await answer_callback_query(bot_token, cb_id, f"Mode diubah ke {param.upper()}")
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                msg_id,
                f"🎛 Mode token diubah ke <b>{param.upper()}</b> (Maks {preset['max_output_tokens']} output tokens, RAG: {'ON' if preset['use_rag'] else 'OFF'}).",
                reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
            )
            return {"ok": True}

        # --- DRAFT ACTIONS (sched / regen / bulk10) ---
        d_res = (
            db.schema("threads")
            .from_("agent_tg_drafts")
            .select("*")
            .eq("id", param)
            .limit(1)
            .execute()
        )
        if not d_res.data:
            await answer_callback_query(bot_token, cb_id, "Draft sudah kedaluwarsa.")
            return {"ok": True}
        draft_row = d_res.data[0]
        draft_acc_id = draft_row["account_id"]

        if action == "sched":
            if draft_row.get("is_scheduled"):
                await answer_callback_query(bot_token, cb_id, "Sudah dijadwalkan sebelumnya.")
                return {"ok": True}

            now_utc = datetime.now(timezone.utc)
            latest_res = (
                db.schema("threads")
                .from_("scheduled_posts")
                .select("scheduled_for")
                .eq("account_id", draft_acc_id)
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
                "account_id": draft_acc_id,
                "text": draft_row["draft_text"],
                "scheduled_for": slot_dt.isoformat(),
                "media": None,
                "status": "scheduled",
                "share_to_instagram": False,
                "parent_id": None,
                "sequence_number": 1,
                "idempotency_key": str(uuid.uuid4()),
            }).execute()

            db.schema("threads").from_("agent_tg_drafts").update({"is_scheduled": True}).eq("id", param).execute()
            slot_wib = slot_dt.astimezone(WIB).strftime("%d %b %H:%M WIB")
            await answer_callback_query(bot_token, cb_id, f"Terjadwal: {slot_wib}")
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                msg_id,
                f"✅ <b>Terjadwal pada {slot_wib}</b>\n\n{_escape_html(draft_row['draft_text'])}",
                reply_markup={"inline_keyboard": [[{"text": "📦 Bulk 10 Post Topik Ini", "callback_data": f"bulk10:{param}"}]]},
            )
            return {"ok": True}

        if action == "regen":
            await answer_callback_query(bot_token, cb_id, "Lagi nyusun variasi baru...")
            await send_chat_action(bot_token, allowed_chat_id, "typing")
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                msg_id,
                "⏳ <i>Sebentar, lagi nyusun ulang variasi baru...</i>",
            )
            try:
                res_new = await generate_single_telegram_draft(draft_acc_id, draft_row["topic"])
                body = (
                    f"Ini variasi barunya ya:\n\n"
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
                await edit_telegram_message(bot_token, allowed_chat_id, msg_id, f"⚠️ Gagal regenerate: {_escape_html(str(e))}")
            return {"ok": True}

        if action == "bulk10":
            await answer_callback_query(bot_token, cb_id, "Menjalankan Bulk 10 Post...")
            background_tasks.add_task(
                execute_bulk_generate_and_schedule,
                account_id=draft_acc_id,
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
                f"⏳ Siap! Lagi proses generate & jadwalkan <b>10 post</b> untuk topik <i>{_escape_html(draft_row['topic'][:60])}</i>...",
            )
            return {"ok": True}

        return {"ok": True}

    # B. HANDLE PESAN TEKS MASUK DARI USER
    msg = update.get("message")
    if not msg or not msg.get("text"):
        return {"ok": True}

    chat_id = str((msg.get("chat") or {}).get("id") or "")
    if chat_id != allowed_chat_id:
        return {"ok": True}

    text_in = msg["text"].strip()
    lower = text_in.lower()
    bal_str = format_tokens_id(active_acc.get("credit_balance", 0))

    # Nyalakan indikator "typing..." langsung begitu pesan diterima
    await send_chat_action(bot_token, allowed_chat_id, "typing")

    if lower in ("/start", "/help", "/menu"):
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            (
                f"Halo! 👋 Aku asisten Ixiera untuk <b>@{_escape_html(active_acc.get('username') or 'account')}</b>.\n"
                f"🪙 Sisa Saldo: <b>{bal_str} Tokens</b> · Mode: <b>{(ag.get('bot_token_mode') or 'hemat').upper()}</b>\n\n"
                f"Kamu bisa langsung chat santai buat diskusi ide, tanya status, ganti akun, atau ketik topik untuk kubuatin draft post."
            ),
            reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
        )
        return {"ok": True}

    if lower in ("/akun", "/accounts", "/switch"):
        kb_rows = []
        for a in user_accounts:
            is_curr = a["id"] == active_acc_id
            kb_rows.append([{
                "text": f"{'✅ ' if is_curr else '👤 '}@{a.get('username')} ({format_tokens_id(a.get('credit_balance', 0))} tok)",
                "callback_data": f"swacc:{a['id']}",
            }])
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            "🔄 <b>Pilih Akun Threads Aktif:</b>",
            reply_markup={"inline_keyboard": kb_rows},
        )
        return {"ok": True}

    if lower in ("/saldo", "/tokens", "/status"):
        q_res = (
            db.schema("threads")
            .from_("scheduled_posts")
            .select("id")
            .eq("account_id", active_acc_id)
            .eq("status", "scheduled")
            .gte("scheduled_for", datetime.now(timezone.utc).isoformat())
            .execute()
        )
        await send_telegram_message(
            bot_token,
            allowed_chat_id,
            (
                f"📊 <b>Status Akun @{_escape_html(active_acc.get('username') or 'account')}</b>\n"
                f"🪙 Sisa Token: <b>{bal_str} Tokens</b>\n"
                f"📅 Antrean Terjadwal: <b>{len(q_res.data or [])} post</b>\n"
                f"⚡ Autopilot: <b>{'AKTIF' if ag.get('is_active') else 'NONAKTIF'}</b>"
            ),
            reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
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

    # Kirim bubble loading sementara + refresh typing indicator
    _, _, loading_msg_id = await send_telegram_message(
        bot_token,
        allowed_chat_id,
        "⏳ <i>Sebentar ya, lagi diproses...</i>",
    )
    await send_chat_action(bot_token, allowed_chat_id, "typing")

    try:
        res = await process_telegram_assistant_message(
            root_agent=ag,
            active_account_id=active_acc_id,
            user_message=text_in,
            available_accounts=user_accounts,
        )

        # Jika AI mendeteksi user ingin ganti akun
        if res["intent"] == "switch_account" and res.get("target_username"):
            matched = next(
                (a for a in user_accounts if (a.get("username") or "").lower() == res["target_username"].lower()),
                None,
            )
            if matched:
                db.schema("threads").from_("ai_agents").update({
                    "active_target_account_id": matched["id"],
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }).eq("id", ag["id"]).execute()
                final_text = (
                    f"{_escape_html(res['reply'])}\n\n"
                    f"✅ Akun aktif dipindah ke <b>@{_escape_html(matched.get('username'))}</b>\n"
                    f"🪙 Terpakai: <b>{format_tokens_id(res['tokens_used'])}</b> | Sisa: <b>{format_tokens_id(matched.get('credit_balance', 0))} Tokens</b>"
                )
                await edit_telegram_message(
                    bot_token,
                    allowed_chat_id,
                    loading_msg_id,
                    final_text,
                    reply_markup=_build_main_menu_keyboard(bool(ag.get("is_active"))),
                )
                return {"ok": True}

        # Jika AI menghasilkan draft post Threads
        if res["intent"] == "draft" and res.get("draft_text"):
            intro = f"{_escape_html(res['reply'])}\n\n" if res.get("reply") else ""
            final_text = (
                f"{intro}"
                f"{_escape_html(res['draft_text'])}\n\n"
                f"🪙 Terpakai: <b>{format_tokens_id(res['tokens_used'])}</b> | "
                f"Sisa: <b>{format_tokens_id(res['remaining_tokens'])} Tokens</b>"
            )
            await edit_telegram_message(
                bot_token,
                allowed_chat_id,
                loading_msg_id,
                final_text,
                reply_markup=_build_draft_keyboard(res["draft_id"]),
            )
            return {"ok": True}

        # Default: Obrolan asisten humanis + tombol cepat relevan
        extra_kb = []
        if len(user_accounts) > 1 and any(w in lower for w in ("akun", "ganti", "pindah", "switch")):
            for a in user_accounts:
                is_curr = a["id"] == active_acc_id
                extra_kb.append([{
                    "text": f"{'✅ ' if is_curr else '🔄 Pindah ke '}@{a.get('username')}",
                    "callback_data": f"swacc:{a['id']}",
                }])
        extra_kb.append([{"text": "☰ Menu Utama", "callback_data": "menu:home"}])

        final_text = (
            f"{_escape_html(res['reply'])}\n\n"
            f"🪙 <i>-{format_tokens_id(res['tokens_used'])} | Sisa {format_tokens_id(res['remaining_tokens'])} Tokens</i>"
        )
        await edit_telegram_message(
            bot_token,
            allowed_chat_id,
            loading_msg_id,
            final_text,
            reply_markup={"inline_keyboard": extra_kb},
        )
    except BillingError as be:
        await edit_telegram_message(bot_token, allowed_chat_id, loading_msg_id, f"⚠️ {_escape_html(be.message)}")
    except Exception as e:
        await edit_telegram_message(bot_token, allowed_chat_id, loading_msg_id, f"⚠️ Ada kendala: {_escape_html(str(e))}")

    return {"ok": True}


@router.post("/bulk-generate", dependencies=[Depends(verify_user)])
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
                post_format=payload.post_format,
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
        post_format=payload.post_format,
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


@router.get("/models", dependencies=[Depends(verify_user)])
async def list_agent_models_alias(provider: str = "gemini"):
    p = (provider or "gemini").lower().strip()
    defaults = {
        "gemini": ["gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.5-pro"],
        "openai": ["gpt-4o-mini", "gpt-4o"],
        "groq": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        "anthropic": ["claude-3-5-haiku-latest", "claude-3-7-sonnet-latest"],
    }
    return {"provider": p, "models": defaults.get(p, defaults["gemini"])}


@router.get("/logs/{account_id}", dependencies=[Depends(verify_user)])
async def list_agent_logs_alias(account_id: str, page: int = 1, limit: int = 5):
    db = get_supabase()
    safe_limit = max(1, min(20, limit))
    safe_page = max(1, page)
    offset = (safe_page - 1) * safe_limit

    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("credit_balance, plan")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    remaining_tokens = int((acc_res.data[0] if acc_res.data else {}).get("credit_balance") or 0)

    all_logs_res = (
        db.schema("threads")
        .from_("agent_logs")
        .select("id, tokens_used")
        .eq("account_id", account_id)
        .execute()
    )
    all_rows = all_logs_res.data or []
    total_logs = len(all_rows)
    total_spent = sum(max(0, int(r.get("tokens_used") or 0)) for r in all_rows)

    ledger_initial = 0
    try:
        led_res = (
            db.schema("threads")
            .from_("credit_ledger")
            .select("delta, reason, created_at")
            .eq("account_id", account_id)
            .gt("delta", 0)
            .order("created_at", desc=True)
            .execute()
        )
        if led_res.data:
            ledger_initial = sum(int(x.get("delta") or 0) for x in led_res.data)
    except Exception:
        ledger_initial = 0

    initial_tokens = max(ledger_initial, remaining_tokens + total_spent)
    if ledger_initial > 0 and remaining_tokens + total_spent > ledger_initial:
        initial_tokens = remaining_tokens + total_spent

    res = (
        db.schema("threads")
        .from_("agent_logs")
        .select("*")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .range(offset, offset + safe_limit - 1)
        .execute()
    )
    total_pages = max(1, (total_logs + safe_limit - 1) // safe_limit)
    return {
        "logs": res.data or [],
        "page": safe_page,
        "limit": safe_limit,
        "total": total_logs,
        "total_pages": total_pages,
        "token_summary": {
            "initial_tokens": initial_tokens,
            "total_spent_tokens": total_spent,
            "remaining_tokens": remaining_tokens,
        },
    }


@router.delete("/logs/{account_id}/{log_id}", dependencies=[Depends(verify_user)])
async def delete_single_agent_log(account_id: str, log_id: str):
    db = get_supabase()
    (
        db.schema("threads")
        .from_("agent_logs")
        .delete()
        .eq("account_id", account_id)
        .eq("id", log_id)
        .execute()
    )
    return {"status": "deleted", "id": log_id}


@router.delete("/logs/{account_id}", dependencies=[Depends(verify_user)])
async def delete_all_agent_logs(account_id: str):
    db = get_supabase()
    (
        db.schema("threads")
        .from_("agent_logs")
        .delete()
        .eq("account_id", account_id)
        .execute()
    )
    return {"status": "cleared"}

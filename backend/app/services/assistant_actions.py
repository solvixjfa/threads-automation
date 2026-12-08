import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from groq import Groq
from google import genai
from google.genai import types

from app.core.config import GEMINI_API_KEY, GROQ_API_KEY
from app.services.rag import get_supabase, search_knowledge, list_knowledge_docs
from app.services.telegram_notifier import detect_telegram_chat_id, configure_telegram_webhook, send_telegram_message, upsert_notification_rules
from app.services.billing import check_and_spend, spend_token_credits, BillingError
from app.services.agent_runner import (
    execute_bulk_generate_and_schedule,
    format_tokens_id,
    get_max_bulk_for_account,
    GEMINI_FALLBACK_MODELS,
    WIB,
)

TOKEN_PRESETS = {
    "hemat": {"max_tokens": 550, "use_rag": False},
    "seimbang": {"max_tokens": 1100, "use_rag": True},
    "maksimal": {"max_tokens": 2200, "use_rag": True},
}


def _clean_json(raw: str) -> str:
    txt = (raw or "").strip()
    if txt.startswith("```"):
        txt = txt.split("\n", 1)[-1]
        if txt.endswith("```"):
            txt = txt[:-3].strip()
    return txt


async def build_account_context(account_id: str, query: str, use_rag: bool = True) -> dict:
    db = get_supabase()
    now_iso = datetime.now(timezone.utc).isoformat()

    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, username, plan, role, credit_balance, ai_provider, custom_gemini_key, custom_groq_key")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise ValueError("Akun Threads tidak ditemukan")
    acc = acc_res.data[0]

    q_res = (
        db.schema("threads")
        .from_("scheduled_posts")
        .select("id, text, scheduled_for, status")
        .eq("account_id", account_id)
        .eq("status", "scheduled")
        .order("scheduled_for", desc=False)
        .execute()
    )
    queued_items = q_res.data or []
    upcoming_items = [x for x in queued_items if (x.get("scheduled_for") or "") >= now_iso] or queued_items
    queue_preview = []
    for item in upcoming_items[:6]:
        dt_str = ""
        if item.get("scheduled_for"):
            dt_str = (
                datetime.fromisoformat(item["scheduled_for"].replace("Z", "+00:00"))
                .astimezone(WIB)
                .strftime("%d %b %H:%M WIB")
            )
        queue_preview.append({
            "id": item["id"],
            "scheduled_for": item.get("scheduled_for"),
            "time_wib": dt_str,
            "snippet": (item.get("text") or "")[:90].replace("\n", " "),
        })

    logs_res = (
        db.schema("threads")
        .from_("agent_logs")
        .select("action_type, summary, posts_created, tokens_used, created_at")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(5)
        .execute()
    )
    recent_logs = logs_res.data or []

    kb_titles: List[str] = []
    kb_snippets: List[str] = []
    try:
        docs = await list_knowledge_docs(account_id)
        kb_titles = [d.get("title") or "Dokumen" for d in (docs or [])[:8]]
    except Exception:
        kb_titles = []

    if use_rag:
        embed_key = acc.get("custom_gemini_key") or GEMINI_API_KEY
        if embed_key:
            try:
                hits = await search_knowledge(account_id, query, limit=2, api_key=embed_key)
                kb_snippets = [f"- [{h.get('title')}]: {(h.get('content') or '')[:220]}" for h in (hits or [])]
            except Exception:
                kb_snippets = []

    ag_res = (
        db.schema("threads")
        .from_("ai_agents")
        .select("is_active, posts_per_day, niche_prompt, tone")
        .eq("account_id", account_id)
        .limit(1)
        .execute()
    )
    ag = ag_res.data[0] if ag_res.data else {}

    return {
        "account": acc,
        "credit_balance": int(acc.get("credit_balance") or 0),
        "max_bulk": get_max_bulk_for_account(acc.get("plan", "free"), acc.get("role", "user")),
        "queue_count": len(queued_items),
        "queue_preview": queue_preview,
        "recent_logs": recent_logs,
        "kb_titles": kb_titles,
        "kb_snippets": kb_snippets,
        "autopilot_active": bool(ag.get("is_active")),
        "posts_per_day": int(ag.get("posts_per_day") or 10),
        "tone": ag.get("tone") or "Edukasi & Insight Kasual",
    }


def _build_system_prompt(acc: dict, ctx: dict, history: List[dict]) -> str:
    queue_lines = [
        f"- id={q['id']} | {q['time_wib']} | \"{q['snippet']}\""
        for q in ctx["queue_preview"]
    ] or ["- Kosong"]
    log_lines = [
        f"- [{l.get('action_type')}] {l.get('summary')} ({l.get('tokens_used', 0)} tok)"
        for l in ctx["recent_logs"]
    ] or ["- Belum ada log"]
    hist_lines = [
        f"{m.get('role', 'user').upper()}: {(m.get('content') or '')[:260]}"
        for m in history[-6:]
    ]

    username = acc.get("username") or "account"
    bal_fmt = format_tokens_id(ctx["credit_balance"])
    auto_status = "AKTIF" if ctx["autopilot_active"] else "NONAKTIF"
    kb_list = ", ".join(ctx["kb_titles"]) if ctx["kb_titles"] else "Tidak ada"
    rag_block = ("\nCuplikan RAG relevan:\n" + "\n".join(ctx["kb_snippets"])) if ctx["kb_snippets"] else ""
    queue_block = "\n".join(queue_lines)
    logs_block = "\n".join(log_lines)
    hist_block = "\n".join(hist_lines) if hist_lines else "- Awal percakapan"
    tone_val = ctx["tone"]

    return (
        f"Kamu adalah AI Assistant Workspace di aplikasi Ixiera (@{username}).\n"
        "Jawab dalam bahasa Indonesia yang jelas, praktis, dan ramah.\n\n"
        "[DATA AKUN AKTIF]\n"
        f"- Saldo token: {bal_fmt} Tokens (Max bulk tier: {ctx['max_bulk']} post)\n"
        f"- Autopilot: {auto_status} ({ctx['posts_per_day']} post/hari)\n"
        f"- Gaya bahasa default: {tone_val}\n"
        f"- Knowledge Base tersedia ({len(ctx['kb_titles'])} doc): {kb_list}\n"
        f"{rag_block}\n\n"
        f"[ANTREAN JADWAL MENDATANG ({ctx['queue_count']} item tampil)]\n"
        f"{queue_block}\n\n"
        "[RIWAYAT LOG AGENT TERBARU]\n"
        f"{logs_block}\n\n"
        "[PERCAKAPAN SEBELUMNYA]\n"
        f"{hist_block}\n\n"
        "[ATURAN FULL AKSI]\n"
        'Jika user meminta tindakan pada data/jadwal/konten, sertakan objek "action" (jika hanya tanya/diskusi, set "action": null):\n'
        '1. "schedule_single": jadwalkan 1 post baru.\n'
        '   payload: {"text": "isi post <460 char>", "delay_minutes": 30}\n'
        '2. "bulk_schedule": generate & jadwalkan banyak post sekaligus.\n'
        f'   payload: {{"topic": "...", "count": 10, "schedule_mode": "daily_15", "tone": "{tone_val}"}}\n'
        '3. "reschedule_post": geser jam antrean post tertentu (gunakan id dari daftar antrean di atas).\n'
        '   payload: {"post_id": "...", "shift_minutes": 60}\n'
        '4. "delete_post": hapus antrean post tertentu (gunakan id dari daftar antrean di atas).\n'
        '   payload: {"post_id": "..."}\n'
        '5. "toggle_autopilot": aktifkan atau matikan autopilot.\n'
        '   payload: {"is_active": true}\n\n'
        "Kembalikan HANYA JSON valid:\n"
        '{"reply":"...","action":null}\n'
        "Contoh action:\n"
        '{"type":"schedule_single","label":"Jadwalkan 1 Post ke Antrean","payload":{"text":"...","delay_minutes":30}}'
    )


async def run_web_assistant_turn(
    account_id: str,
    message: str,
    history: List[dict],
    mode: str = "seimbang",
    max_output_tokens: Optional[int] = None,
    use_rag_override: Optional[bool] = None,
    provider_override: Optional[str] = None,
    model_override: Optional[str] = None,
) -> dict:
    preset = TOKEN_PRESETS.get((mode or "seimbang").lower(), TOKEN_PRESETS["seimbang"])
    use_rag = preset["use_rag"] if use_rag_override is None else bool(use_rag_override)
    max_tok = max(200, min(4000, int(max_output_tokens or preset["max_tokens"])))

    ctx = await build_account_context(account_id, message, use_rag=use_rag)
    acc = ctx["account"]
    provider = (provider_override or acc.get("ai_provider") or "gemini").lower()
    model_name = model_override or None
    system_prompt = _build_system_prompt(acc, ctx, history)

    tx_ref = check_and_spend(account_id, "generate")

    if provider == "groq":
        api_key = acc.get("custom_groq_key") or GROQ_API_KEY
        if not api_key:
            raise ValueError("Groq API Key tidak tersedia.")
        client = Groq(api_key=api_key)
        m_name = model_name or "llama-3.3-70b-versatile"
        comp = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
            model=m_name,
            response_format={"type": "json_object"},
            temperature=0.65,
            max_tokens=max_tok,
        )
        p_tok = getattr(comp.usage, "prompt_tokens", 0) or 0
        c_tok = getattr(comp.usage, "completion_tokens", 0) or 0
        raw_out = comp.choices[0].message.content or "{}"
    else:
        api_key = acc.get("custom_gemini_key") or GEMINI_API_KEY
        if not api_key:
            raise ValueError("Gemini API Key tidak tersedia.")
        client = genai.Client(api_key=api_key)
        cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            max_output_tokens=max_tok,
            temperature=0.65,
        )
        models_to_try = []
        if model_name:
            models_to_try.append(model_name)
        for m_fb in ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]:
            if m_fb not in models_to_try:
                models_to_try.append(m_fb)
        response = None
        errors_by_model = []
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=message, config=cfg)
                break
            except Exception as e:
                errors_by_model.append(f"{m_name}: {e}")
        if not response:
            raise ValueError(f"AI gagal merespons ({errors_by_model[0] if errors_by_model else 'unknown'})")
        p_tok = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        c_tok = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        raw_out = response.text or "{}"

    used_tokens = int(p_tok + c_tok)
    spend_token_credits(account_id, "generate", used_tokens, ref_id=tx_ref)

    db = get_supabase()
    try:
        db.schema("threads").from_("api_call_logs").insert({
            "account_id": account_id,
            "endpoint": "web_assistant",
            "status": 200,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
        }).execute()
    except Exception:
        pass

    try:
        parsed = json.loads(_clean_json(raw_out))
    except Exception:
        parsed = {"reply": raw_out.strip(), "action": None}

    reply_text = (parsed.get("reply") or "").strip() or "Siap, ada yang bisa saya bantu terkait akun atau antrean kamu?"
    action_obj = parsed.get("action") if isinstance(parsed.get("action"), dict) else None
    if action_obj and not action_obj.get("type"):
        action_obj = None

    bal_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("credit_balance")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    remaining = int((bal_res.data[0] if bal_res.data else {}).get("credit_balance") or 0)

    return {
        "reply": reply_text,
        "action": action_obj,
        "tokens_used": used_tokens,
        "remaining_tokens": remaining,
    }


async def execute_assistant_action(account_id: str, action_type: str, payload: dict) -> dict:
    db = get_supabase()
    now_utc = datetime.now(timezone.utc)

    if action_type == "schedule_single":
        text_post = (payload.get("text") or "").strip()
        if not text_post:
            raise ValueError("Teks post kosong.")
        delay_min = max(5, min(1440, int(payload.get("delay_minutes") or 30)))
        slot_dt = now_utc + timedelta(minutes=delay_min)
        db.schema("threads").from_("scheduled_posts").insert({
            "account_id": account_id,
            "text": text_post,
            "scheduled_for": slot_dt.isoformat(),
            "media": None,
            "status": "scheduled",
            "share_to_instagram": False,
            "parent_id": None,
            "sequence_number": 1,
            "idempotency_key": str(uuid.uuid4()),
        }).execute()
        slot_wib = slot_dt.astimezone(WIB).strftime("%d %b %H:%M WIB")
        db.schema("threads").from_("agent_logs").insert({
            "account_id": account_id,
            "action_type": "web_schedule_1",
            "summary": f"Menjadwalkan 1 post via Asisten Web ({slot_wib})",
            "posts_created": 1,
            "tokens_used": 0,
            "telegram_sent": False,
        }).execute()
        return {"message": f"Post berhasil dijadwalkan pada {slot_wib}."}

    if action_type == "bulk_schedule":
        topic = (payload.get("topic") or "").strip()
        if not topic:
            raise ValueError("Topik bulk kosong.")
        count = max(1, min(100, int(payload.get("count") or 10)))
        mode_sched = payload.get("schedule_mode") or "daily_15"
        tone = payload.get("tone") or "Edukasi & Insight Kasual"
        res = await execute_bulk_generate_and_schedule(
            account_id=account_id,
            topic=topic,
            count=count,
            tone=tone,
            schedule_mode=mode_sched,
            source_action="web_assistant_bulk",
        )
        return {
            "message": f"Berhasil menjadwalkan {res['scheduled_count']} post (-{format_tokens_id(res['tokens_used'])} tokens).",
            "remaining_tokens": res["remaining_tokens"],
        }

    if action_type == "reschedule_post":
        post_id = payload.get("post_id")
        if not post_id:
            raise ValueError("ID post tidak ditemukan.")
        shift_min = max(-720, min(10080, int(payload.get("shift_minutes") or 60)))
        row_res = (
            db.schema("threads")
            .from_("scheduled_posts")
            .select("id, scheduled_for")
            .eq("id", post_id)
            .eq("account_id", account_id)
            .limit(1)
            .execute()
        )
        if not row_res.data:
            raise ValueError("Item antrean tidak ditemukan.")
        curr_dt = datetime.fromisoformat(row_res.data[0]["scheduled_for"].replace("Z", "+00:00"))
        new_dt = max(now_utc + timedelta(minutes=5), curr_dt + timedelta(minutes=shift_min))
        db.schema("threads").from_("scheduled_posts").update({"scheduled_for": new_dt.isoformat()}).eq("id", post_id).execute()
        new_wib = new_dt.astimezone(WIB).strftime("%d %b %H:%M WIB")
        return {"message": f"Jadwal post digeser menjadi {new_wib}."}

    if action_type == "delete_post":
        post_id = payload.get("post_id")
        if not post_id:
            raise ValueError("ID post tidak ditemukan.")
        db.schema("threads").from_("scheduled_posts").delete().eq("id", post_id).eq("account_id", account_id).execute()
        return {"message": "Post berhasil dihapus dari antrean."}

    if action_type == "toggle_autopilot":
        target_active = bool(payload.get("is_active"))
        db.schema("threads").from_("ai_agents").upsert({
            "account_id": account_id,
            "is_active": target_active,
            "updated_at": now_utc.isoformat(),
        }, on_conflict="account_id").execute()
        return {"message": f"Autopilot diubah menjadi {'AKTIF' if target_active else 'NONAKTIF'}."}


    if action_type == "connect_telegram_bot":
        bot_token = (payload.get("bot_token") or "").strip()
        chat_id = (payload.get("chat_id") or "").strip()
        if not bot_token:
            raise ValueError("Bot Token Telegram wajib diisi.")
        if not chat_id:
            detected = await detect_telegram_chat_id(bot_token)
            chat_id = detected["chat_id"]
        secret = uuid.uuid4().hex[:24]
        await configure_telegram_webhook(bot_token, account_id, secret)
        db.schema("threads").from_("ai_agents").upsert({
            "account_id": account_id,
            "telegram_bot_token": bot_token,
            "telegram_chat_id": chat_id,
            "telegram_webhook_secret": secret,
            "telegram_enabled": True,
            "updated_at": now_utc.isoformat(),
        }, on_conflict="account_id").execute()
        await send_telegram_message(bot_token, chat_id, "<b>Ixiera AI Agent</b>\nKoneksi Telegram berhasil diaktifkan.")
        return {"message": f"Telegram terhubung ke Chat ID {chat_id}."}

    if action_type == "toggle_telegram_notification":
        event_key = (payload.get("event_key") or "").strip()
        if not event_key:
            raise ValueError("event_key notifikasi wajib ada.")
        is_enabled = bool(payload.get("is_enabled", True))
        frequency = payload.get("frequency") or "realtime"
        config_json = payload.get("config_json") if isinstance(payload.get("config_json"), dict) else {}
        upsert_notification_rules(account_id, [{
            "event_key": event_key,
            "is_enabled": is_enabled,
            "frequency": frequency,
            "config_json": config_json,
        }])
        state_label = "AKTIF" if is_enabled else "NONAKTIF"
        return {"message": f"Notifikasi '{event_key}' diubah menjadi {state_label}."}

    raise ValueError(f"Tipe aksi tidak dikenali: {action_type}")

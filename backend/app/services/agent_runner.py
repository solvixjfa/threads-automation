import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from groq import Groq
from google import genai
from google.genai import types

from app.core.config import GEMINI_API_KEY, GROQ_API_KEY
from app.services.rag import get_supabase, search_knowledge
from app.services.billing import check_and_spend, spend_token_credits, BillingError
from app.services.telegram_notifier import send_telegram_message

WIB = timezone(timedelta(hours=7))
GEMINI_FALLBACK_MODELS = ("gemini-2.5-flash", "gemini-2.0-flash")

BULK_LIMITS_BY_PLAN = {
    "none": 10,
    "free": 10,
    "trial": 10,
    "starter": 25,
    "paid_credit": 25,
    "pro": 50,
    "paid_byok": 50,
    "business": 100,
    "agency": 100,
}


def format_tokens_id(val: int) -> str:
    return f"{int(val or 0):,}".replace(",", ".")


def get_max_bulk_for_account(plan: str, role: str = "user") -> int:
    if role == "admin":
        return 100
    return BULK_LIMITS_BY_PLAN.get((plan or "free").lower(), 10)


def compute_safe_schedule_slots(
    count: int,
    schedule_mode: str = "every_1h",
    start_at: Optional[datetime] = None,
    active_start_hour: int = 7,
    active_end_hour: int = 22,
) -> List[datetime]:
    now_utc = datetime.now(timezone.utc)
    base = start_at if (start_at and start_at > now_utc) else (now_utc + timedelta(minutes=10))
    slots: List[datetime] = []

    safe_start = max(0, min(22, int(active_start_hour)))
    safe_end = max(safe_start + 1, min(23, int(active_end_hour)))

    if schedule_mode in ("daily_10", "daily_15", "daily_20"):
        daily_target = {"daily_10": 10, "daily_15": 15, "daily_20": 20}[schedule_mode]
        span_minutes = max(60, (safe_end - safe_start) * 60)
        step_minutes = max(15, span_minutes // daily_target)

        cursor_wib = base.astimezone(WIB)
        day_offset = 0
        while len(slots) < count:
            target_day = (cursor_wib + timedelta(days=day_offset)).date()
            day_start_wib = datetime(target_day.year, target_day.month, target_day.day, safe_start, 0, tzinfo=WIB)
            for idx in range(daily_target):
                if len(slots) >= count:
                    break
                candidate_wib = day_start_wib + timedelta(minutes=idx * step_minutes)
                if candidate_wib.hour > safe_end:
                    break
                candidate_utc = candidate_wib.astimezone(timezone.utc)
                if candidate_utc > base:
                    slots.append(candidate_utc)
            day_offset += 1
        return slots

    step_minutes = {
        "every_15m": 15,
        "every_30m": 30,
        "every_45m": 45,
        "every_1h": 60,
        "every_2h": 120,
    }.get(schedule_mode, 60)

    cursor = base
    for _ in range(count):
        local_wib = cursor.astimezone(WIB)
        if local_wib.hour >= safe_end:
            next_day = local_wib.date() + timedelta(days=1)
            local_wib = datetime(next_day.year, next_day.month, next_day.day, safe_start, 0, tzinfo=WIB)
            cursor = local_wib.astimezone(timezone.utc)
        elif local_wib.hour < safe_start:
            local_wib = datetime(local_wib.year, local_wib.month, local_wib.day, safe_start, 0, tzinfo=WIB)
            cursor = local_wib.astimezone(timezone.utc)

        slots.append(cursor)
        cursor = cursor + timedelta(minutes=step_minutes)

    return slots


def _parse_json_posts(raw_text: str) -> List[str]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()
    parsed = json.loads(cleaned)
    items = parsed.get("posts") or parsed.get("options") or []
    result = []
    for item in items:
        if isinstance(item, str) and item.strip():
            result.append(item.strip())
        elif isinstance(item, dict):
            txt = (item.get("content") or item.get("text") or "").strip()
            if txt:
                result.append(txt)
    return result


async def _generate_single_batch(
    account: dict,
    topic: str,
    batch_size: int,
    tone: str,
    provider: str,
    model_name: Optional[str],
    context_text: str,
    avoid_list: List[str],
) -> tuple[List[str], int]:
    account_id = account["id"]
    custom_gemini = account.get("custom_gemini_key")
    custom_groq = account.get("custom_groq_key")
    db = get_supabase()

    avoid_block = "\n".join([f"- {t[:110]}" for t in avoid_list[-20:]]) if avoid_list else "None"

    prompt = f"""You are an expert Meta Threads Ghostwriter & Growth Strategist.
Generate {batch_size} UNIQUE, high-engagement Threads posts about the topic below.

[TOPIC / NICHE]
{topic}

[TONE / STYLE]
{tone}

[BRAND KNOWLEDGE (RAG)]
{context_text if context_text else "No specific brand document."}

[ALREADY GENERATED / RECENT POSTS - DO NOT REPEAT ANGLES OR HOOKS]
{avoid_block}

[RULES]
1. Create exactly {batch_size} distinct posts (vary formats: sharp one-liners, tactical mini-lists, contrarian takes, relatable observations, and open questions).
2. Each post MUST be under 480 characters, natural, human-sounding, and formatted with clean line breaks for Threads readability. Avoid hashtag spam.
3. Return ONLY valid JSON with key "posts":
{{
  "posts": [
    {{"content": "..."}},
    {{"content": "..."}}
  ]
}}
"""

    if provider == "groq":
        api_key = custom_groq or GROQ_API_KEY
        if not api_key:
            raise ValueError("Groq API Key tidak tersedia. Tambahkan key di Settings.")
        client = Groq(api_key=api_key)
        m_name = model_name or "llama-3.3-70b-versatile"
        comp = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=m_name,
            response_format={"type": "json_object"},
            temperature=0.78,
            max_tokens=3600,
        )
        p_tok = getattr(comp.usage, "prompt_tokens", 0) or 0
        c_tok = getattr(comp.usage, "completion_tokens", 0) or 0
        try:
            db.schema("threads").from_("api_call_logs").insert({
                "account_id": account_id,
                "endpoint": "agent_bulk_generate",
                "status": 200,
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
            }).execute()
        except Exception:
            pass
        posts = _parse_json_posts(comp.choices[0].message.content or "{}")
        return posts[:batch_size], (p_tok + c_tok)
    else:
        api_key = custom_gemini or GEMINI_API_KEY
        if not api_key:
            raise ValueError("Gemini API Key tidak tersedia. Tambahkan key di Settings.")
        client = genai.Client(api_key=api_key)
        cfg = types.GenerateContentConfig(response_mime_type="application/json", max_output_tokens=4096, temperature=0.78)
        models_to_try = [model_name] if model_name else list(GEMINI_FALLBACK_MODELS)
        response = None
        last_err = ""
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=prompt, config=cfg)
                break
            except Exception as e:
                last_err = str(e)
        if not response:
            raise ValueError(f"Gemini gagal: {last_err}")
        p_tok = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        c_tok = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        try:
            db.schema("threads").from_("api_call_logs").insert({
                "account_id": account_id,
                "endpoint": "agent_bulk_generate",
                "status": 200,
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
            }).execute()
        except Exception:
            pass
        posts = _parse_json_posts(response.text or "{}")
        return posts[:batch_size], (p_tok + c_tok)


async def generate_single_telegram_draft(account_id: str, topic: str) -> dict:
    """Generate 1 draft cepat dari chat Telegram, potong token aktual, dan simpan untuk tombol inline."""
    db = get_supabase()
    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, username, plan, credit_balance, ai_provider, custom_gemini_key, custom_groq_key")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise ValueError("Akun Threads tidak ditemukan")
    account = acc_res.data[0]

    ag_res = db.schema("threads").from_("ai_agents").select("*").eq("account_id", account_id).limit(1).execute()
    ag = ag_res.data[0] if ag_res.data else {}

    provider = (ag.get("provider") or account.get("ai_provider") or "gemini").lower()
    model_name = ag.get("model_name") or None
    tone = ag.get("tone") or "Edukasi & Insight Kasual"

    gemini_embed_key = account.get("custom_gemini_key") or GEMINI_API_KEY
    context_text = ""
    if gemini_embed_key:
        try:
            k_docs = await search_knowledge(account_id, topic, limit=3, api_key=gemini_embed_key)
            context_text = "\n".join([f"- [{k.get('title')}]: {k.get('content')}" for k in k_docs])
        except Exception:
            context_text = ""

    recent_res = (
        db.schema("threads")
        .from_("scheduled_posts")
        .select("text")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(8)
        .execute()
    )
    avoid_list = [r["text"] for r in (recent_res.data or []) if r.get("text")]

    tx_ref = check_and_spend(account_id, "generate")
    posts, used_tokens = await _generate_single_batch(
        account=account,
        topic=topic,
        batch_size=1,
        tone=tone,
        provider=provider,
        model_name=model_name,
        context_text=context_text,
        avoid_list=avoid_list,
    )
    if not posts:
        raise ValueError("AI gagal menghasilkan draft")

    spend_token_credits(account_id, "generate", used_tokens, ref_id=tx_ref)

    bal_res = db.schema("threads").from_("threads_accounts").select("credit_balance").eq("id", account_id).limit(1).execute()
    remaining_tokens = int((bal_res.data[0] if bal_res.data else {}).get("credit_balance") or 0)

    draft_ins = (
        db.schema("threads")
        .from_("agent_tg_drafts")
        .insert({
            "account_id": account_id,
            "topic": topic[:400],
            "draft_text": posts[0],
            "tokens_used": used_tokens,
        })
        .execute()
    )
    draft_id = draft_ins.data[0]["id"] if draft_ins.data else ""

    db.schema("threads").from_("agent_logs").insert({
        "account_id": account_id,
        "action_type": "telegram_chat_draft",
        "summary": f"Draft via Telegram untuk '{topic[:45]}'",
        "posts_created": 0,
        "tokens_used": used_tokens,
        "telegram_sent": True,
    }).execute()

    return {
        "draft_id": draft_id,
        "draft_text": posts[0],
        "tokens_used": used_tokens,
        "remaining_tokens": remaining_tokens,
    }


async def execute_bulk_generate_and_schedule(
    account_id: str,
    topic: str,
    count: int,
    tone: str = "Edukasi & Insight Kasual",
    schedule_mode: str = "daily_15",
    start_at_iso: Optional[str] = None,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    job_id: Optional[str] = None,
    source_action: str = "bulk_generate",
) -> dict:
    db = get_supabase()
    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, username, plan, role, plan_expires_at, credit_balance, ai_provider, custom_gemini_key, custom_groq_key")
        .eq("id", account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise ValueError("Akun Threads tidak ditemukan")

    account = acc_res.data[0]
    max_allowed = get_max_bulk_for_account(account.get("plan", "free"), account.get("role", "user"))
    target_count = max(1, min(int(count), max_allowed))

    agent_res = db.schema("threads").from_("ai_agents").select("*").eq("account_id", account_id).limit(1).execute()
    agent_cfg = agent_res.data[0] if agent_res.data else {}

    chosen_provider = (provider or agent_cfg.get("provider") or account.get("ai_provider") or "gemini").lower()
    chosen_model = model_name or agent_cfg.get("model_name") or None
    active_start = agent_cfg.get("active_start_hour", 7)
    active_end = agent_cfg.get("active_end_hour", 22)

    gemini_embed_key = account.get("custom_gemini_key") or GEMINI_API_KEY
    context_text = ""
    if gemini_embed_key:
        try:
            k_docs = await search_knowledge(account_id, topic, limit=3, api_key=gemini_embed_key)
            context_text = "\n".join([f"- [{k.get('title')}]: {k.get('content')}" for k in k_docs])
        except Exception:
            context_text = ""

    recent_res = (
        db.schema("threads")
        .from_("scheduled_posts")
        .select("text")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(15)
        .execute()
    )
    avoid_list = [r["text"] for r in (recent_res.data or []) if r.get("text")]

    start_dt = None
    if start_at_iso:
        try:
            start_dt = datetime.fromisoformat(start_at_iso.replace("Z", "+00:00"))
        except Exception:
            start_dt = None

    all_generated: List[str] = []
    total_tokens_used = 0
    remaining = target_count
    status_final = "completed"
    err_msg = None

    while remaining > 0:
        batch_size = min(10, remaining)
        try:
            tx_ref = check_and_spend(account_id, "generate")
            batch_posts, used_tokens = await _generate_single_batch(
                account=account,
                topic=topic,
                batch_size=batch_size,
                tone=tone,
                provider=chosen_provider,
                model_name=chosen_model,
                context_text=context_text,
                avoid_list=avoid_list + all_generated,
            )
            spend_token_credits(account_id, "generate", used_tokens, ref_id=tx_ref)
            total_tokens_used += used_tokens
        except BillingError as be:
            err_msg = be.message
            status_final = "partial" if all_generated else "failed"
            break
        except Exception as e:
            err_msg = str(e)
            status_final = "partial" if all_generated else "failed"
            break

        if not batch_posts:
            break

        all_generated.extend(batch_posts)
        remaining -= len(batch_posts)

        if job_id:
            db.schema("threads").from_("agent_jobs").update({
                "total_generated": len(all_generated),
                "tokens_used": total_tokens_used,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", job_id).execute()

    if not all_generated:
        if job_id:
            db.schema("threads").from_("agent_jobs").update({
                "status": "failed",
                "error_message": err_msg or "Gagal generate konten",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", job_id).execute()
        raise ValueError(err_msg or "Gagal menghasilkan post")

    slots = compute_safe_schedule_slots(
        count=len(all_generated),
        schedule_mode=schedule_mode,
        start_at=start_dt,
        active_start_hour=active_start,
        active_end_hour=active_end,
    )

    rows_to_insert = []
    preview_items = []
    for text_item, slot_dt in zip(all_generated, slots):
        rows_to_insert.append({
            "account_id": account_id,
            "text": text_item,
            "scheduled_for": slot_dt.isoformat(),
            "media": None,
            "status": "scheduled",
            "share_to_instagram": False,
            "parent_id": None,
            "sequence_number": 1,
            "idempotency_key": str(uuid.uuid4()),
        })
        preview_items.append({
            "text": text_item,
            "scheduled_for": slot_dt.isoformat(),
        })

    db.schema("threads").from_("scheduled_posts").insert(rows_to_insert).execute()

    bal_res = db.schema("threads").from_("threads_accounts").select("credit_balance").eq("id", account_id).limit(1).execute()
    remaining_tokens = int((bal_res.data[0] if bal_res.data else {}).get("credit_balance") or 0)

    if job_id:
        db.schema("threads").from_("agent_jobs").update({
            "total_generated": len(all_generated),
            "tokens_used": total_tokens_used,
            "status": status_final,
            "error_message": err_msg,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", job_id).execute()

    tg_sent = False
    bot_token = agent_cfg.get("telegram_bot_token")
    chat_id = agent_cfg.get("telegram_chat_id")
    if bot_token and chat_id and agent_cfg.get("telegram_notify_on_generate", True):
        first_wib = slots[0].astimezone(WIB).strftime("%d %b %H:%M WIB")
        last_wib = slots[-1].astimezone(WIB).strftime("%d %b %H:%M WIB")
        sample = all_generated[0][:140].replace("<", "&lt;").replace(">", "&gt;")
        msg = (
            f"🤖 <b>Ixiera AI Agent (@{account.get('username') or 'account'})</b>\n"
            f"✅ Berhasil menjadwalkan <b>{len(all_generated)} post</b> otomatis.\n"
            f"📌 Topik: <i>{topic[:80]}</i>\n"
            f"🕒 Jadwal: {first_wib} → {last_wib}\n"
            f"🪙 Token: <b>-{format_tokens_id(total_tokens_used)}</b> | Sisa: <b>{format_tokens_id(remaining_tokens)}</b>\n\n"
            f"📝 Contoh Post #1:\n\"{sample}...\""
        )
        tg_sent, _ = await send_telegram_message(bot_token, chat_id, msg)

    summary = f"Menjadwalkan {len(all_generated)} post ({format_tokens_id(total_tokens_used)} tokens) untuk '{topic[:45]}'"
    db.schema("threads").from_("agent_logs").insert({
        "account_id": account_id,
        "action_type": source_action,
        "summary": summary,
        "posts_created": len(all_generated),
        "tokens_used": total_tokens_used,
        "telegram_sent": tg_sent,
    }).execute()

    return {
        "scheduled_count": len(all_generated),
        "tokens_used": total_tokens_used,
        "remaining_tokens": remaining_tokens,
        "status": status_final,
        "warning": err_msg,
        "telegram_sent": tg_sent,
        "posts": preview_items,
    }


async def run_autopilot_tick():
    db = get_supabase()
    agents_res = db.schema("threads").from_("ai_agents").select("*").eq("is_active", True).execute()
    agents = agents_res.data or []
    if not agents:
        return

    now_iso = datetime.now(timezone.utc).isoformat()
    for ag in agents:
        account_id = ag["account_id"]
        try:
            niche = (ag.get("niche_prompt") or "").strip()
            if not niche:
                continue

            q_res = (
                db.schema("threads")
                .from_("scheduled_posts")
                .select("id, scheduled_for")
                .eq("account_id", account_id)
                .eq("status", "scheduled")
                .gte("scheduled_for", now_iso)
                .order("scheduled_for", desc=True)
                .execute()
            )
            queued = q_res.data or []
            buffer_min = int(ag.get("min_buffer_posts") or 5)
            if len(queued) >= buffer_min:
                continue

            daily_target = max(1, min(25, int(ag.get("posts_per_day") or 10)))
            if daily_target >= 18:
                pace_mode = "daily_20"
            elif daily_target >= 13:
                pace_mode = "daily_15"
            elif daily_target >= 8:
                pace_mode = "daily_10"
            else:
                pace_mode = "every_1h"

            last_slot_iso = None
            if queued and queued[0].get("scheduled_for"):
                last_dt = datetime.fromisoformat(queued[0]["scheduled_for"].replace("Z", "+00:00"))
                last_slot_iso = (last_dt + timedelta(minutes=30)).isoformat()

            await execute_bulk_generate_and_schedule(
                account_id=account_id,
                topic=niche,
                count=daily_target,
                tone=ag.get("tone") or "Edukasi & Insight Kasual",
                schedule_mode=pace_mode,
                start_at_iso=last_slot_iso,
                provider=ag.get("provider") or "gemini",
                model_name=ag.get("model_name"),
                source_action="autopilot_fill",
            )

            db.schema("threads").from_("ai_agents").update({
                "last_run_at": datetime.now(timezone.utc).isoformat(),
                "last_error": None,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", ag["id"]).execute()
        except Exception as e:
            logging.error(f"[AI Agent Autopilot] acc={account_id} err={e}")
            db.schema("threads").from_("ai_agents").update({
                "last_error": str(e)[:300],
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", ag["id"]).execute()


async def agent_worker_loop():
    await asyncio.sleep(20)
    while True:
        try:
            await run_autopilot_tick()
        except Exception as e:
            logging.error(f"[Agent Worker Loop] Error: {e}")
        await asyncio.sleep(900)

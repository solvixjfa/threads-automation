import asyncio
import json
import re
import random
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
GEMINI_FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash")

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

TOKEN_MODE_PRESETS = {
    "hemat": {"max_output_tokens": 350, "use_rag": False, "avoid_limit": 3},
    "seimbang": {"max_output_tokens": 700, "use_rag": True, "avoid_limit": 6},
    "maksimal": {"max_output_tokens": 1800, "use_rag": True, "avoid_limit": 12},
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


def sanitize_threads_text(raw: str) -> str:
    if not raw:
        return ""
    txt = raw.replace("\r\n", "\n").replace("\r", "\n")
    txt = re.sub(r"```[a-zA-Z0-9_-]*\n?", "", txt).replace("```", "")
    txt = re.sub(r"\*{3}(.+?)\*{3}", r"\1", txt, flags=re.DOTALL)
    txt = re.sub(r"\*{2}(.+?)\*{2}", r"\1", txt, flags=re.DOTALL)
    txt = re.sub(r"(?<!\w)\*([^\s*][^*]*?[^\s*])\*(?!\w)", r"\1", txt)
    txt = re.sub(r"_{2}(.+?)_{2}", r"\1", txt, flags=re.DOTALL)
    txt = txt.replace("***", "").replace("**", "")
    txt = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", txt)
    txt = re.sub(r"(?m)^\s*[-=*_]{3,}\s*$", "", txt)
    txt = re.sub(r"(?m)^\s*\*\s+", "• ", txt)
    txt = re.sub(r"`([^`]+)`", r"\1", txt)
    txt = re.sub(r"[ \t]+\n", "\n", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def split_threads_stack(text: str, max_len: int = 480) -> List[str]:
    clean = sanitize_threads_text(text)
    if not clean:
        return []
    if len(clean) <= max_len:
        return [clean]

    paragraphs = [p.strip() for p in re.split(r"\n+", clean) if p.strip()]
    parts: List[str] = []
    current = ""

    for p in paragraphs:
        candidate = f"{current}\n\n{p}".strip() if current else p
        if len(candidate) <= max_len:
            current = candidate
            continue

        if current:
            parts.append(current.strip())
            current = ""

        if len(p) <= max_len:
            current = p
            continue

        sentences = re.findall(r"[^.!?]+[.!?]+|[^.!?]+$", p) or [p]
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            cand_s = f"{current} {s}".strip() if current else s
            if len(cand_s) <= max_len:
                current = cand_s
            else:
                if current:
                    parts.append(current.strip())
                while len(s) > max_len:
                    cut = s.rfind(" ", 0, max_len)
                    if cut <= 0:
                        cut = max_len
                    parts.append(s[:cut].strip())
                    s = s[cut:].strip()
                current = s

    if current:
        parts.append(current.strip())
    return [x for x in parts if x]


def _clean_json_str(raw_text: str) -> str:
    cleaned = (raw_text or "").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()
    return cleaned


def _parse_json_posts(raw_text: str) -> List[str]:
    cleaned = _clean_json_str(raw_text)
    items = []
    try:
        parsed = json.loads(cleaned, strict=False)
        if isinstance(parsed, list):
            items = parsed
        elif isinstance(parsed, dict):
            items = parsed.get("posts") or parsed.get("options") or parsed.get("threads") or []
    except Exception:
        # Fallback salvaging jika JSON terpotong di tengah oleh batas token
        matches = re.findall(r'"(?:content|text)"\s*:\s*"((?:\\.|[^"\\])*)"', cleaned, flags=re.DOTALL)
        for m in matches:
            try:
                items.append(json.loads(f'"{m}"', strict=False))
            except Exception:
                items.append(m.replace("\\n", "\n").replace('\\"', '"'))

    result = []
    for item in items:
        if isinstance(item, str) and item.strip():
            cleaned_item = sanitize_threads_text(item)
            if cleaned_item:
                result.append(cleaned_item)
        elif isinstance(item, dict):
            raw_val = item.get("content") or item.get("text") or item.get("thread") or item.get("parts") or ""
            if isinstance(raw_val, list):
                raw_val = "\n\n".join(str(x) for x in raw_val if str(x).strip())
            cleaned_item = sanitize_threads_text(str(raw_val))
            if cleaned_item:
                result.append(cleaned_item)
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
    max_output_tokens: int = 8192,
    post_format: str = "auto",
) -> tuple[List[str], int]:
    account_id = account["id"]
    custom_gemini = account.get("custom_gemini_key")
    custom_groq = account.get("custom_groq_key")
    db = get_supabase()

    avoid_block = "\n".join([f"- {t[:90]}" for t in avoid_list[-12:]]) if avoid_list else "None"

    if post_format == "thread":
        length_rule = (
            "Write each item as an in-depth multi-part Threads story/breakdown (750 to 1,400 chars total, "
            "separated into 2 to 4 clear paragraphs so it splits cleanly into a stacked thread)."
        )
    elif post_format == "single":
        length_rule = "Keep each post concise and punchy under 450 chars (single post)."
    else:
        length_rule = (
            "Mix concise single posts (under 450 chars) and deeper multi-paragraph posts (700-1,200 chars) "
            "when the insight needs a stacked thread breakdown."
        )

    prompt = f"""Write {batch_size} UNIQUE Threads posts about: {topic}
Tone: {tone}
Brand context: {context_text if context_text else "None"}
Avoid repeating:
{avoid_block}

Rules:
- {length_rule}
- Natural human Bahasa Indonesia (or match topic language), clean line breaks, no hashtag spam.
- STRICT PLAIN TEXT ONLY: NEVER use markdown symbols like ***, **, *, #, ---, or backticks.
Return ONLY JSON: {{"posts":[{{"content":"..."}}]}}"""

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
            max_tokens=max_output_tokens,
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
        cfg = types.GenerateContentConfig(
            response_mime_type="application/json",
            max_output_tokens=max_output_tokens,
            temperature=0.78,
        )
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


async def process_telegram_assistant_message(
    root_agent: dict,
    active_account_id: str,
    user_message: str,
    available_accounts: List[dict],
    force_draft: bool = False,
) -> dict:
    """
    Asisten pribadi humanis untuk Telegram:
    - Bisa diajak ngobrol, jawab pertanyaan seputar akun/jadwal/fitur, atau pindah akun.
    - Otomatis deteksi kapan user cuma tanya/ngobrol vs minta dibuatkan draft konten.
    - Hemat token sesuai pengaturan bot_token_mode & bot_max_output_tokens.
    """
    db = get_supabase()
    acc_res = (
        db.schema("threads")
        .from_("threads_accounts")
        .select("id, username, plan, credit_balance, ai_provider, custom_gemini_key, custom_groq_key")
        .eq("id", active_account_id)
        .limit(1)
        .execute()
    )
    if not acc_res.data:
        raise ValueError("Akun Threads aktif tidak ditemukan")
    account = acc_res.data[0]

    provider = (root_agent.get("provider") or account.get("ai_provider") or "gemini").lower()
    model_name = root_agent.get("model_name") or None
    tone = root_agent.get("tone") or "Edukasi & Insight Kasual"

    mode = (root_agent.get("bot_token_mode") or "hemat").lower()
    preset = TOKEN_MODE_PRESETS.get(mode, TOKEN_MODE_PRESETS["hemat"])
    max_out = int(root_agent.get("bot_max_output_tokens") or preset["max_output_tokens"])
    max_out = max(150, min(4000, max_out))
    use_rag = bool(root_agent.get("bot_use_rag")) if mode == "custom" else bool(root_agent.get("bot_use_rag") or preset["use_rag"])

    context_text = ""
    if use_rag:
        gemini_embed_key = account.get("custom_gemini_key") or GEMINI_API_KEY
        if gemini_embed_key:
            try:
                k_limit = 1 if mode == "seimbang" else 3
                k_docs = await search_knowledge(active_account_id, user_message, limit=k_limit, api_key=gemini_embed_key)
                context_text = "\n".join([f"- {k.get('title')}: {(k.get('content') or '')[:220]}" for k in k_docs])
            except Exception:
                context_text = ""

    avoid_list: List[str] = []
    if force_draft or any(w in user_message.lower() for w in ("buat", "bikin", "draft", "ide", "thread", "post", "konten", "tulis")):
        recent_res = (
            db.schema("threads")
            .from_("scheduled_posts")
            .select("text")
            .eq("account_id", active_account_id)
            .order("created_at", desc=True)
            .limit(preset["avoid_limit"])
            .execute()
        )
        avoid_list = [r["text"][:80] for r in (recent_res.data or []) if r.get("text")]

    custom_persona = (root_agent.get("bot_custom_prompt") or "").strip()
    if not custom_persona:
        custom_persona = (
            "Kamu adalah asisten pribadi Ixiera yang hangat, santai, cerdas, dan humanis (pakai bahasa Indonesia natural, "
            "jangan kaku seperti robot). Bantu user mengelola akun Meta Threads, ide konten, dan penjadwalan."
        )

    other_usernames = [f"@{a.get('username')}" for a in available_accounts if a.get("username")]
    accounts_summary = ", ".join(other_usernames) if other_usernames else f"@{account.get('username')}"

    system_prompt = f"""{custom_persona}

[KONTEKS AKUN SAAT INI]
- Akun aktif: @{account.get('username')} (Sisa saldo: {format_tokens_id(account.get('credit_balance', 0))} Tokens)
- Semua akun Threads terhubung milik user: {accounts_summary} (user BISA ganti akun langsung dari Telegram lewat tombol/perintah /akun atau sebut username-nya)
- Autopilot: {'AKTIF' if root_agent.get('is_active') else 'NONAKTIF'} ({root_agent.get('posts_per_day', 10)} post/hari)
- Gaya bahasa konten default: {tone}
{f'- Brand Knowledge: {context_text}' if context_text else ''}
{f'- Hindari topik mirip: {avoid_list}' if avoid_list else ''}

[TUGAS]
Pahami maksud pesan user:
1. Jika user bertanya, curhat, minta saran, cek status, atau tanya soal ganti akun -> set intent="chat" (atau intent="switch_account" jika user menyebut username akun tujuan), jawab ramah & ringkas di "reply", dan isi "draft_text": null.
2. Jika user meminta dibuatkan post/thread/ide konten (atau force_draft={force_draft}) -> set intent="draft", tulis sapaan singkat 1 kalimat di "reply", dan tulis isi post Threads siap tayang (<460 karakter, natural, tanpa spam hashtag) di "draft_text".

Balas HANYA JSON valid:
{{"intent":"chat|draft|switch_account","reply":"...","draft_text":null,"target_username":null}}"""

    tx_ref = check_and_spend(active_account_id, "generate")

    if provider == "groq":
        api_key = account.get("custom_groq_key") or GROQ_API_KEY
        if not api_key:
            raise ValueError("Groq API Key tidak tersedia.")
        client = Groq(api_key=api_key)
        m_name = model_name or "llama-3.3-70b-versatile"
        comp = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            model=m_name,
            response_format={"type": "json_object"},
            temperature=0.72,
            max_tokens=max_out,
        )
        p_tok = getattr(comp.usage, "prompt_tokens", 0) or 0
        c_tok = getattr(comp.usage, "completion_tokens", 0) or 0
        raw_out = comp.choices[0].message.content or "{}"
    else:
        api_key = account.get("custom_gemini_key") or GEMINI_API_KEY
        if not api_key:
            raise ValueError("Gemini API Key tidak tersedia.")
        client = genai.Client(api_key=api_key)
        cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            max_output_tokens=max_out,
            temperature=0.72,
        )
        models_to_try = [model_name] if model_name else list(GEMINI_FALLBACK_MODELS)
        response = None
        last_err = ""
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=user_message, config=cfg)
                break
            except Exception as e:
                last_err = str(e)
        if not response:
            raise ValueError(f"AI gagal merespons: {last_err}")
        p_tok = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        c_tok = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        raw_out = response.text or "{}"

    used_tokens = int(p_tok + c_tok)
    spend_token_credits(active_account_id, "generate", used_tokens, ref_id=tx_ref)

    try:
        db.schema("threads").from_("api_call_logs").insert({
            "account_id": active_account_id,
            "endpoint": "telegram_assistant",
            "status": 200,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
        }).execute()
    except Exception:
        pass

    try:
        parsed = json.loads(_clean_json_str(raw_out))
    except Exception:
        parsed = {"intent": "chat", "reply": raw_out.strip(), "draft_text": None, "target_username": None}

    intent = (parsed.get("intent") or "chat").lower()
    reply_msg = (parsed.get("reply") or "").strip()
    draft_text = (parsed.get("draft_text") or "").strip() or None
    target_username = (parsed.get("target_username") or "").strip().lstrip("@") or None

    if force_draft and not draft_text and reply_msg:
        draft_text = reply_msg
        intent = "draft"

    bal_res = db.schema("threads").from_("threads_accounts").select("credit_balance").eq("id", active_account_id).limit(1).execute()
    remaining_tokens = int((bal_res.data[0] if bal_res.data else {}).get("credit_balance") or 0)

    draft_id = ""
    if intent == "draft" and draft_text:
        draft_ins = (
            db.schema("threads")
            .from_("agent_tg_drafts")
            .insert({
                "account_id": active_account_id,
                "topic": user_message[:400],
                "draft_text": draft_text,
                "tokens_used": used_tokens,
            })
            .execute()
        )
        draft_id = draft_ins.data[0]["id"] if draft_ins.data else ""

    db.schema("threads").from_("agent_logs").insert({
        "account_id": active_account_id,
        "action_type": f"tg_{intent}",
        "summary": f"Chat Telegram ({mode}): '{user_message[:42]}'",
        "posts_created": 0,
        "tokens_used": used_tokens,
        "telegram_sent": True,
    }).execute()

    return {
        "intent": intent,
        "reply": reply_msg,
        "draft_text": draft_text,
        "draft_id": draft_id,
        "target_username": target_username,
        "tokens_used": used_tokens,
        "remaining_tokens": remaining_tokens,
    }


async def generate_single_telegram_draft(account_id: str, topic: str) -> dict:
    """Wrapper cepat untuk tombol Regenerate draft di Telegram."""
    db = get_supabase()
    ag_res = db.schema("threads").from_("ai_agents").select("*").eq("account_id", account_id).limit(1).execute()
    ag = ag_res.data[0] if ag_res.data else {"provider": "gemini", "tone": "Edukasi & Insight Kasual"}
    res = await process_telegram_assistant_message(
        root_agent=ag,
        active_account_id=account_id,
        user_message=f"Buatkan 1 variasi baru post Threads tentang: {topic}",
        available_accounts=[],
        force_draft=True,
    )
    return {
        "draft_id": res["draft_id"],
        "draft_text": res["draft_text"] or res["reply"],
        "tokens_used": res["tokens_used"],
        "remaining_tokens": res["remaining_tokens"],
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
    post_format: str = "auto",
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
    if source_action == "autopilot_fill":
        try:
            all_kb_res = (
                db.schema("threads")
                .from_("brand_knowledge")
                .select("category, title, content")
                .eq("account_id", account_id)
                .limit(30)
                .execute()
            )
            all_kb = all_kb_res.data or []
            if all_kb:
                picked = random.sample(all_kb, min(3, len(all_kb)))
                context_text = "\n".join(
                    [f"- [{k.get('category') or 'general'} | {k.get('title')}]: {k.get('content')}" for k in picked]
                )
        except Exception:
            context_text = ""
    elif gemini_embed_key:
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
        .limit(12)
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
        batch_size = min(3 if post_format == 'thread' else 5, remaining)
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
                post_format=post_format,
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

    child_rows_to_insert = []
    preview_items = []
    total_parts_scheduled = 0

    for text_item, slot_dt in zip(all_generated, slots):
        stack_parts = split_threads_stack(text_item, max_len=480)
        if not stack_parts:
            continue
        root_res = (
            db.schema("threads")
            .from_("scheduled_posts")
            .insert({
                "account_id": account_id,
                "text": stack_parts[0],
                "scheduled_for": slot_dt.isoformat(),
                "media": None,
                "status": "scheduled",
                "share_to_instagram": False,
                "parent_id": None,
                "sequence_number": 1,
                "idempotency_key": str(uuid.uuid4()),
            })
            .execute()
        )
        root_id = root_res.data[0]["id"] if root_res.data else None
        total_parts_scheduled += 1

        if root_id and len(stack_parts) > 1:
            prev_id = root_id
            for seq_idx, part_txt in enumerate(stack_parts[1:], start=2):
                child_res = (
                    db.schema("threads")
                    .from_("scheduled_posts")
                    .insert({
                        "account_id": account_id,
                        "text": part_txt,
                        "scheduled_for": slot_dt.isoformat(),
                        "media": None,
                        "status": "scheduled",
                        "share_to_instagram": False,
                        "parent_id": prev_id,
                        "sequence_number": seq_idx,
                        "idempotency_key": str(uuid.uuid4()),
                    })
                    .execute()
                )
                if child_res.data:
                    prev_id = child_res.data[0]["id"]
                total_parts_scheduled += 1

        preview_items.append({
            "text": "\n\n---\n\n".join(stack_parts) if len(stack_parts) > 1 else stack_parts[0],
            "parts": stack_parts,
            "parts_count": len(stack_parts),
            "scheduled_for": slot_dt.isoformat(),
        })

    if child_rows_to_insert:
        db.schema("threads").from_("scheduled_posts").insert(child_rows_to_insert).execute()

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
            f"✨ <b>Jadwal Otomatis Selesai (@{account.get('username') or 'account'})</b>\n"
            f"✅ <b>{len(all_generated)} post</b> sudah masuk antrean.\n"
            f"📌 Topik: <i>{topic[:80]}</i>\n"
            f"🕒 Jadwal: {first_wib} → {last_wib}\n"
            f"🪙 Token: <b>-{format_tokens_id(total_tokens_used)}</b> | Sisa: <b>{format_tokens_id(remaining_tokens)}</b>\n\n"
            f"📝 Contoh Post #1:\n\"{sample}...\""
        )
        tg_sent, _, _ = await send_telegram_message(bot_token, chat_id, msg)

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
                post_format=ag.get("post_format") or "auto",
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

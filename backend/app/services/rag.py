import os
import json
import logging
import httpx
from google import genai
from google.genai import types
from supabase import create_client, Client
from groq import Groq

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_KEY = os.getenv("GROQ_API_KEY", "")

DEFAULT_GEMINI_MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
DEFAULT_GROQ_MODELS = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]

def get_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def get_all_raw_models() -> list[str]:
    client = genai.Client(api_key=GEMINI_KEY)
    models = []
    try:
        for m in client.models.list():
            models.append(getattr(m, 'name', str(m)))
    except Exception as e:
        logging.error(f"Failed to list models: {str(e)}")
    return models

GEMINI_NON_TEXT_MARKERS = (
    "tts", "image", "embedding", "transcribe", "robotics",
    "computer-use", "antigravity", "deep-research", "lyria",
    "nano-banana", "omni", "preview"
)
GROQ_NON_TEXT_MARKERS = ("whisper", "tts", "guard", "canopylabs", "saudi", "english")

def _is_text_model(model_id: str, markers: tuple) -> bool:
    lower = (model_id or "").lower()
    return not any(m in lower for m in markers)

async def get_available_models(account_id: str, provider: str) -> list[dict]:
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key").eq("id", account_id).limit(1).execute()
    acc = acc_res.data[0] if acc_res.data else {}
    
    if provider == "groq":
        api_key = acc.get("custom_groq_key") or GROQ_KEY
        if not api_key: return [{"id": m, "name": m} for m in DEFAULT_GROQ_MODELS]
        try:
            async with httpx.AsyncClient() as client:
                res = await client.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {api_key}"})
                if res.status_code == 200:
                    data = res.json().get("data", [])
                    filtered = [
                        {"id": m["id"], "name": m["id"]}
                        for m in data
                        if m.get("active", True)
                        and m.get("context_window", 0) > 0
                        and _is_text_model(m["id"], GROQ_NON_TEXT_MARKERS)
                    ]
                    if filtered: return filtered
        except Exception: pass
        return [{"id": m, "name": m} for m in DEFAULT_GROQ_MODELS]
    else:
        api_key = acc.get("custom_gemini_key") or GEMINI_KEY
        if not api_key: return [{"id": m, "name": m} for m in DEFAULT_GEMINI_MODELS]
        try:
            async with httpx.AsyncClient() as client:
                res = await client.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}")
                if res.status_code == 200:
                    data = res.json().get("models", [])
                    valid = []
                    seen = set()
                    for m in data:
                        if "generateContent" not in m.get("supportedGenerationMethods", []):
                            continue
                        name = m["name"].replace("models/", "")
                        if name in seen: continue
                        
                        name_lower = name.lower()
                        # 1. Hanya izinkan Flash & Gemma
                        if not ("flash" in name_lower or "gemma" in name_lower):
                            continue
                        # 2. Buang yang expired (2.5)
                        if any(x in name_lower for x in ["2.5-flash", "2.5-pro", "2.5-flash-lite"]):
                            continue
                        # 3. Buang sampah (tts, preview, image, omni, dll)
                        if not _is_text_model(name, GEMINI_NON_TEXT_MARKERS):
                            continue
                        seen.add(name)
                        valid.append({"id": name, "name": name})
                    if valid: return valid
        except Exception: pass
        return [{"id": m, "name": m} for m in DEFAULT_GEMINI_MODELS]

def extract_vector(response) -> list[float]:
    if hasattr(response, 'embeddings') and response.embeddings:
        first = response.embeddings[0]
        if hasattr(first, 'values'): return list(first.values)
        if isinstance(first, (list, tuple)): return list(first)
    if hasattr(response, 'embedding') and response.embedding:
        if hasattr(response.embedding, 'values'): return list(response.embedding.values)
        if isinstance(response.embedding, (list, tuple)): return list(response.embedding)
    if hasattr(response, 'values'): return list(response.values)
    raise ValueError("Failed to parse embedding")

def generate_embedding(text: str, api_key: str) -> list[float]:
    client = genai.Client(api_key=api_key)
    models_to_try = ["gemini-embedding-2", "gemini-embedding-001"]
    embed_config = types.EmbedContentConfig(output_dimensionality=768)
    last_err = ""
    for model_name in models_to_try:
        try:
            res = client.models.embed_content(model=model_name, contents=text, config=embed_config)
            return extract_vector(res)
        except Exception as e:
            err_str = str(e)
            last_err = err_str
            logging.error(f"[Embedding] {model_name} failed: {err_str}")
            if "API_KEY_INVALID" in err_str or "API key not valid" in err_str:
                raise Exception("Your Custom Gemini API Key is invalid (needed for RAG embeddings).")
    raise RuntimeError(f"Failed to generate embedding: {last_err}")

async def store_knowledge(account_id: str, title: str, content: str, category: str = "general"):
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key").eq("id", account_id).limit(1).execute()
    api_key = acc_res.data[0].get("custom_gemini_key") if acc_res.data and acc_res.data[0].get("custom_gemini_key") else GEMINI_KEY
    embed_text = f"[{category}] {title}: {content}".strip()
    embedding = generate_embedding(embed_text, api_key)
    data = {"account_id": account_id, "title": title, "content": content, "category": category, "embedding": embedding}
    res = db.schema("threads").from_("brand_knowledge").insert(data).execute()
    return res.data

async def backfill_unembedded_knowledge(account_id: str):
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key").eq("id", account_id).limit(1).execute()
    api_key = acc_res.data[0].get("custom_gemini_key") if acc_res.data and acc_res.data[0].get("custom_gemini_key") else GEMINI_KEY
    res = db.schema("threads").from_("brand_knowledge").select("id, content").eq("account_id", account_id).is_("embedding", "null").execute()
    updated_count = 0
    for row in (res.data or []):
        vec = generate_embedding(row["content"], api_key)
        db.schema("threads").from_("brand_knowledge").update({"embedding": vec}).eq("id", row["id"]).execute()
        updated_count += 1
    return {"total_unembedded_found": len(res.data or []), "successfully_updated": updated_count}

async def search_knowledge(account_id: str, query: str, limit: int = 3, api_key: str = None):
    if not api_key: api_key = GEMINI_KEY
    db = get_supabase()
    try:
        query_vector = generate_embedding(query, api_key)
        res = db.rpc("match_brand_knowledge", {
            "query_embedding": query_vector, "match_threshold": 0.3, "match_count": limit, "p_account_id": account_id
        }).execute()
        return res.data or []
    except Exception as e:
        logging.warning(f"[RAG] Vector search fallback (embedding unavailable): {str(e)}")
        res = db.schema("threads").from_("brand_knowledge").select("category, title, content").eq("account_id", account_id).order("created_at", desc=True).limit(limit).execute()
        return res.data or []



async def search_post_history(account_id: str, query: str, limit: int = 2, api_key: str = None):
    if not api_key: api_key = GEMINI_KEY
    try:
        query_vector = generate_embedding(query, api_key)
    except Exception as e:
        logging.error(f"search_post_history embedding failed: {str(e)}")
        return []
    db = get_supabase()
    try:
        res = db.rpc("match_post_history", {
            "query_embedding": query_vector, "match_threshold": 0.3, "match_count": limit, "p_account_id": account_id
        }).execute()
        return res.data or []
    except Exception as e:
        logging.error(f"search_post_history RPC failed: {str(e)}")
        return []


def save_post_to_history_sync(account_id: str, threads_media_id: str, text: str, posted_at: str = None, api_key: str = None):
    if not text or len(text.strip()) < 50:
        return None
    db = get_supabase()
    if not api_key:
        try:
            acc = db.schema("threads").from_("threads_accounts").select("custom_gemini_key").eq("id", account_id).limit(1).execute()
            api_key = (acc.data[0].get("custom_gemini_key") if acc.data else None) or GEMINI_KEY
        except Exception:
            api_key = GEMINI_KEY
    try:
        embedding = generate_embedding(text, api_key)
    except Exception as e:
        logging.error(f"save_post_to_history embedding failed: {str(e)}")
        return None
    try:
        res = db.schema("threads").from_("post_history").upsert({
            "account_id": account_id,
            "threads_media_id": threads_media_id,
            "text": text,
            "embedding": embedding,
            "posted_at": posted_at,
        }, on_conflict="threads_media_id").execute()
        logging.info(f"[post_history] saved media_id={threads_media_id} len={len(text)}")
        return res.data
    except Exception as e:
        logging.error(f"save_post_to_history insert failed: {str(e)}")
        return None


def backfill_post_history_from_scheduled(account_id: str) -> dict:
    """Backfill post_history dari scheduled_posts (data lokal, gak butuh Meta API)."""
    db = get_supabase()

    # 1. Ambil semua post published dari scheduled_posts
    sp_res = db.schema("threads").from_("scheduled_posts") \
        .select("published_media_id, text, scheduled_for") \
        .eq("account_id", account_id) \
        .eq("status", "published") \
        .execute()
    all_posts = [sp for sp in (sp_res.data or []) if sp.get("published_media_id") and sp.get("text")]

    # 2. Ambil yang udah ada di post_history
    ph_res = db.schema("threads").from_("post_history") \
        .select("threads_media_id") \
        .eq("account_id", account_id) \
        .execute()
    existing = {row["threads_media_id"] for row in (ph_res.data or [])}

    # 3. Filter yang belum ada
    to_process = [sp for sp in all_posts if sp["published_media_id"] not in existing]

    # 4. Embed + insert per item
    inserted = 0
    failed = 0
    for sp in to_process:
        try:
            result = save_post_to_history_sync(
                account_id=account_id,
                threads_media_id=sp["published_media_id"],
                text=sp["text"],
                posted_at=sp.get("scheduled_for"),
            )
            if result:
                inserted += 1
            else:
                failed += 1
        except Exception as e:
            logging.error(f"[backfill] failed {sp['published_media_id']}: {e}")
            failed += 1

    return {
        "total_published_posts": len(all_posts),
        "already_in_history": len(existing),
        "newly_inserted": inserted,
        "failed": failed,
    }


async def list_knowledge_docs(account_id: str) -> list[dict]:
    db = get_supabase()
    res = db.schema("threads").from_("brand_knowledge").select("id, title, category").eq("account_id", account_id).order("created_at", desc=True).execute()
    return res.data or []

async def generate_rag_post(account_id: str, topic: str, tone: str = "Edukasi & Insight Kasual", custom_prompt: str = None, provider: str = "gemini", model_name: str = None, selected_knowledge_ids: list[str] = None) -> list[dict]:
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key, credit_balance").eq("id", account_id).limit(1).execute()
    
    if not acc_res.data: raise Exception("Account not found")
    acc = acc_res.data[0]
    
    custom_gemini = acc.get("custom_gemini_key")
    custom_groq = acc.get("custom_groq_key")
    credits = acc.get("credit_balance", 0)
    
    if provider == "groq":
        api_key_to_use = custom_groq if custom_groq else GROQ_KEY
        is_using_saas = not custom_groq
        if not api_key_to_use: raise Exception("Groq API Key is missing on server. Please add your own key.")
    else:
        api_key_to_use = custom_gemini if custom_gemini else GEMINI_KEY
        is_using_saas = not custom_gemini
        if not api_key_to_use: raise Exception("Gemini API Key is missing on server. Please add your own key.")

    if is_using_saas and credits <= 0:
        raise Exception("Insufficient AI Credits. Please add your own API Key for this provider in Settings or top up.")

    if selected_knowledge_ids and len(selected_knowledge_ids) > 0:
        knowledge_res = db.schema("threads").from_("brand_knowledge").select("category, title, content").in_("id", selected_knowledge_ids).eq("account_id", account_id).execute()
        knowledge = knowledge_res.data or []
    else:
        gemini_embed_key = custom_gemini if custom_gemini else GEMINI_KEY
        if not gemini_embed_key: raise Exception("Gemini API Key is required for RAG embeddings. Please add it in Settings.")
        knowledge = await search_knowledge(account_id, topic, limit=3, api_key=gemini_embed_key)
    context_text = "\n".join([f"- [{k.get('category', 'Fakta')} - {k.get('title')}]: {k.get('content')}" for k in knowledge])

    recent_res = db.schema("threads").from_("scheduled_posts").select("text, status, scheduled_for").eq("account_id", account_id).order("scheduled_for", desc=True).limit(5).execute()
    recent_history = "\n".join([f"- [{p['status'].upper()}] {p['text'][:150]}..." for p in recent_res.data]) if recent_res.data else "No recent posts."

    tone_instruction = f"[CUSTOM INSTRUCTION]\n{custom_prompt}" if (tone == "Custom Prompt" and custom_prompt) else f"[TONE / STYLE]\n{tone}"

    prompt = f"""You are a professional Threads Content Strategist.
Create a 3-DAY CONTENT PLAN based on the TOPIC below. Avoid repeating recent posts.
[RECENT POSTS]
{recent_history}
[RAG KNOWLEDGE BASE]
{context_text if context_text else "No specific RAG document."}
[TOPIC]
{topic}
{tone_instruction}
[OUTPUT INSTRUCTIONS]
1. Create 3 different posts for Day 1, Day 2, and Day 3.
2. MUST return a pure JSON object with a single key "options" containing the array:
{{
  "options": [
    {{"id": "1", "title": "Day 1: [Title]", "content": "..."}},
    {{"id": "2", "title": "Day 2: [Title]", "content": "..."}},
    {{"id": "3", "title": "Day 3: [Title]", "content": "..."}}
  ]
}}
"""

    result_options = []
    
    if provider == "groq":
        try:
            groq_client = Groq(api_key=api_key_to_use)
            model_to_run = model_name or "llama-3.3-70b-versatile"
            chat_completion = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model_to_run,
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=2500,
            )
            logging.info(f"[Token] Groq Prompt: {chat_completion.usage.prompt_tokens}, Completion: {chat_completion.usage.completion_tokens}")
            prompt_t = chat_completion.usage.prompt_tokens
            comp_t = chat_completion.usage.completion_tokens
            logging.info(f"[Token] Groq Prompt: {prompt_t}, Completion: {comp_t}")
            try:
                db.schema("threads").from_("api_call_logs").insert({"account_id": account_id, "endpoint": "generate_post", "status": 200, "prompt_tokens": prompt_t, "completion_tokens": comp_t}).execute()
            except: pass
            prompt_t = getattr(chat_completion.usage, "prompt_tokens", 0) or 0
            comp_t = getattr(chat_completion.usage, "completion_tokens", 0) or 0
            try:
                db.schema("threads").from_("api_call_logs").insert({"account_id": account_id, "endpoint": "repurpose", "status": 200, "prompt_tokens": prompt_t, "completion_tokens": comp_t}).execute()
            except Exception: pass
            parsed = json.loads(chat_completion.choices[0].message.content)
            result_options = parsed.get("options", [])
        except Exception as e:
            raise Exception(f"Groq Generation Failed: {str(e)}")
    else:
        client = genai.Client(api_key=api_key_to_use)
        gen_config = types.GenerateContentConfig(response_mime_type="application/json", max_output_tokens=2500)
        response = None
        models_to_try = [model_name] if model_name else DEFAULT_GEMINI_MODELS

        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=prompt, config=gen_config)
                break
            except Exception as e:
                last_error = str(e)
                if "API_KEY_INVALID" in last_error or "API key not valid" in last_error:
                    raise Exception("Your Custom Gemini API Key is invalid.")
        
        if not response: raise Exception(f"Gemini failed. Last error: {last_error}")
        
        logging.info(f"[Token] Gemini Prompt: {response.usage_metadata.prompt_token_count}, Completion: {response.usage_metadata.candidates_token_count}")
        prompt_t = getattr(response.usage_metadata, 'prompt_token_count', 0)
        comp_t = getattr(response.usage_metadata, 'candidates_token_count', 0)
        logging.info(f"[Token] Gemini Prompt: {prompt_t}, Completion: {comp_t}")
        try:
            db.schema("threads").from_("api_call_logs").insert({"account_id": account_id, "endpoint": "generate_post", "status": 200, "prompt_tokens": prompt_t, "completion_tokens": comp_t}).execute()
        except: pass
        raw_text = response.text.strip()
        if raw_text.startswith("```json"): raw_text = raw_text.replace("```json", "", 1).rstrip("`").strip()
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict) and isinstance(parsed.get("options"), list):
            result_options = parsed["options"]
        elif isinstance(parsed, list):
            result_options = parsed
        else:
            raise Exception(f"AI returned unexpected JSON structure: {type(parsed).__name__}")

    if is_using_saas and (prompt_t + comp_t) > 0:
        from app.services.billing import spend_token_credits
        spend_token_credits(account_id, "generate", prompt_t + comp_t)
    if not isinstance(result_options, list) or not result_options:
        raise Exception("AI returned empty content.")

    valid_options = [
        o for o in result_options
        if isinstance(o, dict) and (o.get("content") or "").strip()
    ]
    if not valid_options:
        raise Exception("AI returned empty content (all options blank).")

    return valid_options

async def repurpose_content(account_id: str, source_text: str, angle: str, provider: str = "gemini", model_name: str = None) -> list[dict]:
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key, credit_balance").eq("id", account_id).limit(1).execute()
    
    if not acc_res.data: raise Exception("Account not found")
    acc = acc_res.data[0]
    
    custom_gemini = acc.get("custom_gemini_key")
    custom_groq = acc.get("custom_groq_key")
    credits = acc.get("credit_balance", 0)
    
    if provider == "groq":
        api_key_to_use = custom_groq if custom_groq else GROQ_KEY
        is_using_saas = not custom_groq
        if not api_key_to_use: raise Exception("Groq API Key is missing on server. Please add your own key.")
    else:
        api_key_to_use = custom_gemini if custom_gemini else GEMINI_KEY
        is_using_saas = not custom_gemini
        if not api_key_to_use: raise Exception("Gemini API Key is missing on server. Please add your own key.")

    if is_using_saas and credits <= 0:
        raise Exception("Insufficient AI Credits. Please add your own API Key for this provider in Settings or top up.")

    prompt = f"""You are a professional Threads Copywriter.
Your task is to REWRITE / REPURPOSE the original text below into 3 different variations.
Do not invent new facts, just change the format, tone, and structure to fit the requested angle.

[REQUESTED ANGLE]
{angle}

[ORIGINAL TEXT]
{source_text}

[OUTPUT INSTRUCTIONS]
1. Create 3 different variations.
2. MUST return a pure JSON object with a single key "options" containing the array:
{{
  "options": [
    {{"id": "1", "content": "Variation 1 text..."}},
    {{"id": "2", "content": "Variation 2 text..."}},
    {{"id": "3", "content": "Variation 3 text..."}}
  ]
}}
"""

    result_options = []
    prompt_t, comp_t = 0, 0
    
    if provider == "groq":
        try:
            groq_client = Groq(api_key=api_key_to_use)
            model_to_run = model_name or "llama-3.3-70b-versatile"
            chat_completion = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model_to_run,
                response_format={"type": "json_object"},
                temperature=0.7,
            )
            prompt_t = getattr(chat_completion.usage, "prompt_tokens", 0) or 0
            comp_t = getattr(chat_completion.usage, "completion_tokens", 0) or 0
            try:
                db.schema("threads").from_("api_call_logs").insert({"account_id": account_id, "endpoint": "repurpose", "status": 200, "prompt_tokens": prompt_t, "completion_tokens": comp_t}).execute()
            except Exception: pass
            parsed = json.loads(chat_completion.choices[0].message.content)
            result_options = parsed.get("options", [])
        except Exception as e:
            raise Exception(f"Groq Generation Failed: {str(e)}")
    else:
        client = genai.Client(api_key=api_key_to_use)
        gen_config = types.GenerateContentConfig(response_mime_type="application/json")
        response = None
        models_to_try = [model_name] if model_name else DEFAULT_GEMINI_MODELS

        last_error = ""
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=prompt, config=gen_config)
                break
            except Exception as e:
                last_error = str(e)
        
        if not response: raise Exception(f"Gemini failed. Last error: {last_error}")
        
        prompt_t = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        comp_t = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        raw_text = response.text.strip()
        if raw_text.startswith("```json"): raw_text = raw_text.replace("```json", "", 1).rstrip("`").strip()
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict) and isinstance(parsed.get("options"), list):
            result_options = parsed["options"]
        elif isinstance(parsed, list):
            result_options = parsed
        else:
            raise Exception(f"AI returned unexpected JSON structure: {type(parsed).__name__}")

    if is_using_saas and (prompt_t + comp_t) > 0:
        from app.services.billing import spend_token_credits
        spend_token_credits(account_id, "repurpose", prompt_t + comp_t)
    if not isinstance(result_options, list) or not result_options:
        raise Exception("AI returned empty content.")

    valid_options = [
        o for o in result_options
        if isinstance(o, dict) and (o.get("content") or "").strip()
    ]
    if not valid_options:
        raise Exception("AI returned empty content (all options blank).")

    return valid_options

async def get_repurpose_recommendations(account_id: str) -> list[dict]:
    db = get_supabase()
    
    # 1. Ambil semua posts & metriknya (sama kayak logic get-analytics)
    posts_res = db.schema("threads").from_("posts").select(
        "id, threads_media_id, created_at, post_metrics(views, likes, replies, reposts, snapshot_label)"
    ).eq("account_id", account_id).execute()
    
    if not posts_res.data:
        return []

    # 2. Ambil teks dari scheduled_posts
    sp_res = db.schema("threads").from_("scheduled_posts").select(
        "text, media, published_media_id, scheduled_for"
    ).eq("account_id", account_id).eq("status", "published").execute()
    
    sp_map = {str(sp.get("published_media_id")): sp for sp in (sp_res.data or []) if sp.get("published_media_id")}

    formatted = []
    for p in posts_res.data:
        media_id = str(p.get("threads_media_id"))
        sp = sp_map.get(media_id)
        
        # Skip kalau teksnya gak ketemu atau kosong
        if not sp or not sp.get("text"):
            continue
            
        latest_metrics = next((m for m in p.get("post_metrics", []) if m.get("snapshot_label") == "latest"), None)
        if not latest_metrics and p.get("post_metrics"):
            latest_metrics = p.get("post_metrics")[0]
            
        views = latest_metrics.get("views", 0) if latest_metrics else 0
        likes = latest_metrics.get("likes", 0) if latest_metrics else 0
        
        # Hitung Engagement Rate kasar
        er = ((likes + latest_metrics.get("replies", 0) + latest_metrics.get("reposts", 0)) / views * 100) if views > 0 and latest_metrics else 0
        
        formatted.append({
            "id": p["id"],
            "text": sp["text"],
            "media": sp.get("media"),
            "views": views,
            "likes": likes,
            "er": round(er, 2),
            "posted_at": sp.get("scheduled_for") or p.get("created_at")
        })

    # 3. Urutkan berdasarkan Views terbanyak, ambil 5 teratas
    formatted.sort(key=lambda x: x["views"], reverse=True)
    return formatted[:5]

async def score_draft_ai(account_id: str, text: str, provider: str = "groq", model_name: str = None) -> dict:
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key, credit_balance").eq("id", account_id).limit(1).execute()
    
    if not acc_res.data: raise Exception("Account not found")
    acc = acc_res.data[0]
    
    custom_gemini = acc.get("custom_gemini_key")
    custom_groq = acc.get("custom_groq_key")
    credits = acc.get("credit_balance", 0)
    
    if provider == "groq":
        api_key_to_use = custom_groq if custom_groq else GROQ_KEY
        is_using_saas = not custom_groq
        if not api_key_to_use: raise Exception("Groq API Key is missing.")
    else:
        api_key_to_use = custom_gemini if custom_gemini else GEMINI_KEY
        is_using_saas = not custom_gemini
        if not api_key_to_use: raise Exception("Gemini API Key is missing.")

    if is_using_saas and credits <= 0:
        raise Exception("Insufficient AI Credits. Please add your own API Key or top up.")

    prompt = f"""You are an expert Threads Copywriter and Editor.
Analyze the following draft post and provide a deep, honest critique.

[DRAFT TEXT]
{text}

[OUTPUT INSTRUCTIONS]
Evaluate the draft based on:
1. Hook strength (Does it grab attention?)
2. Tone (Is it natural, not robotic?)
3. Grammar & Typo
4. Call to Action / Engagement potential.

MUST return a pure JSON object with this exact structure:
{{
  "score": <integer between 0-100>,
  "feedback": [
    "Point 1 about the draft...",
    "Point 2 about the draft..."
  ]
}}
"""

    result = {"score": 0, "feedback": []}
    prompt_t, comp_t = 0, 0
    
    if provider == "groq":
        try:
            groq_client = Groq(api_key=api_key_to_use)
            model_to_run = model_name or "llama-3.3-70b-versatile"
            chat_completion = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model_to_run,
                response_format={"type": "json_object"},
                temperature=0.5,
            )
            prompt_t = getattr(chat_completion.usage, "prompt_tokens", 0) or 0
            comp_t = getattr(chat_completion.usage, "completion_tokens", 0) or 0
            result = json.loads(chat_completion.choices[0].message.content)
        except Exception as e:
            raise Exception(f"Groq Analysis Failed: {str(e)}")
    else:
        client = genai.Client(api_key=api_key_to_use)
        gen_config = types.GenerateContentConfig(response_mime_type="application/json")
        response = None
        models_to_try = [model_name] if model_name else DEFAULT_GEMINI_MODELS

        last_error = ""
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=prompt, config=gen_config)
                break
            except Exception as e:
                last_error = str(e)
        
        if not response: raise Exception(f"Gemini failed. Last error: {last_error}")
        
        prompt_t = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        comp_t = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        raw_text = response.text.strip()
        if raw_text.startswith("```json"): raw_text = raw_text.replace("```json", "", 1).rstrip("`").strip()
        result = json.loads(raw_text)

    if is_using_saas:
        if (prompt_t + comp_t) > 0:
            from app.services.billing import spend_token_credits
            spend_token_credits(account_id, "deep_scoring", prompt_t + comp_t)

    return result

async def improve_draft_ai(account_id: str, text: str, provider: str = "groq", model_name: str = None) -> str:
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key, credit_balance").eq("id", account_id).limit(1).execute()
    
    if not acc_res.data: raise Exception("Account not found")
    acc = acc_res.data[0]
    
    custom_gemini = acc.get("custom_gemini_key")
    custom_groq = acc.get("custom_groq_key")
    credits = acc.get("credit_balance", 0)
    
    if provider == "groq":
        api_key_to_use = custom_groq if custom_groq else GROQ_KEY
        is_using_saas = not custom_groq
        if not api_key_to_use: raise Exception("Groq API Key is missing.")
    else:
        api_key_to_use = custom_gemini if custom_gemini else GEMINI_KEY
        is_using_saas = not custom_gemini
        if not api_key_to_use: raise Exception("Gemini API Key is missing.")

    if is_using_saas and credits <= 0:
        raise Exception("Insufficient AI Credits. Please add your own API Key or top up.")

    prompt = f"""You are an expert Threads copywriter.
Improve the following draft. Make it more engaging, fix typos, improve the hook, and make it sound natural for Threads. 
Keep the core meaning and the original language (Indonesian/English). Do not add hashtags unless it already has them.

[DRAFT]
{text}

[OUTPUT INSTRUCTIONS]
Return ONLY the improved text. No explanations, no quotes, just the plain text.
"""

    improved_text = ""
    prompt_t, comp_t = 0, 0
    
    if provider == "groq":
        try:
            groq_client = Groq(api_key=api_key_to_use)
            model_to_run = model_name or "llama-3.3-70b-versatile"
            chat_completion = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model_to_run,
                temperature=0.7,
            )
            prompt_t = getattr(chat_completion.usage, "prompt_tokens", 0) or 0
            comp_t = getattr(chat_completion.usage, "completion_tokens", 0) or 0
            improved_text = chat_completion.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Groq Failed: {str(e)}")
    else:
        client = genai.Client(api_key=api_key_to_use)
        response = None
        models_to_try = [model_name] if model_name else DEFAULT_GEMINI_MODELS

        last_error = ""
        for m_name in models_to_try:
            try:
                # Gemini gak butuh config JSON karena outputnya string biasa
                response = client.models.generate_content(model=m_name, contents=prompt)
                break
            except Exception as e:
                last_error = str(e)
        
        if not response: raise Exception(f"Gemini failed: {last_error}")
        prompt_t = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        comp_t = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
        improved_text = response.text.strip()

    if is_using_saas and (prompt_t + comp_t) > 0:
        from app.services.billing import spend_token_credits
        spend_token_credits(account_id, "improve_draft", prompt_t + comp_t)

    return improved_text

async def label_topics_ai(account_id: str, clusters: list, provider: str = "groq", model_name: str = None) -> list:
    """Enhance topic cluster names using LLM. Returns list of enhanced names."""
    db = get_supabase()
    acc_res = db.schema("threads").from_("threads_accounts").select("custom_gemini_key, custom_groq_key, credit_balance").eq("id", account_id).limit(1).execute()
    
    if not acc_res.data: raise Exception("Account not found")
    acc = acc_res.data[0]
    
    custom_gemini = acc.get("custom_gemini_key")
    custom_groq = acc.get("custom_groq_key")
    credits = acc.get("credit_balance", 0)
    
    if provider == "groq":
        api_key_to_use = custom_groq if custom_groq else GROQ_KEY
        is_using_saas = not custom_groq
    else:
        api_key_to_use = custom_gemini if custom_gemini else GEMINI_KEY
        is_using_saas = not custom_gemini
    
    if not api_key_to_use:
        raise Exception(f"{provider.title()} API Key missing")
    
    if is_using_saas and credits <= 0:
        raise Exception("Insufficient AI Credits. Add your own API Key or top up.")
    
    # Build prompt with all clusters
    prompt = "You are analyzing Threads post clusters. For each cluster, give a short, natural topic name (3-5 words max) in Bahasa Indonesia that captures the theme.\n\n"
    for i, c in enumerate(clusters):
        prompt += f"--- Cluster {i+1} ({c.get('count', 0)} posts) ---\n"
        for s in (c.get('samples') or [])[:2]:
            prompt += f"- {s}\n"
        prompt += "\n"
    
    prompt += 'Return ONLY a JSON object like this: {"topics": ["Name 1", "Name 2", "Name 3", "Name 4"]} - one name per cluster in order.\n'
    
    result_names = []
    prompt_t, comp_t = 0, 0
    
    try:
        if provider == "groq":
            from groq import Groq
            client = Groq(api_key=api_key_to_use)
            model = model_name or "llama-3.3-70b-versatile"
            completion = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model,
                response_format={"type": "json_object"},
                temperature=0.5,
            )
            prompt_t = getattr(completion.usage, "prompt_tokens", 0) or 0
            comp_t = getattr(completion.usage, "completion_tokens", 0) or 0
            parsed = json.loads(completion.choices[0].message.content)
        else:
            client = genai.Client(api_key=api_key_to_use)
            response = client.models.generate_content(
                model=model_name or "gemini-3.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            prompt_t = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
            comp_t = getattr(response.usage_metadata, "candidates_token_count", 0) or 0
            raw = response.text.strip()
            if raw.startswith("```json"): raw = raw.replace("```json", "", 1).rstrip("`").strip()
            parsed = json.loads(raw)
        
        result_names = parsed.get("topics", [])
    except Exception as e:
        raise Exception(f"AI labeling failed: {str(e)}")
    
    # Charge 1 credit if using SaaS key
    if is_using_saas:
        if (prompt_t + comp_t) > 0:
            from app.services.billing import spend_token_credits
            spend_token_credits(account_id, "label_topics", prompt_t + comp_t)
    
    return result_names

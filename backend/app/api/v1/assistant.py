import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag import get_supabase
from app.services.billing import BillingError
from app.services.telegram_notifier import (
    get_account_notification_rules,
    upsert_notification_rules,
    send_daily_dashboard_report,
    send_telegram_message,
)
from app.services.assistant_actions import (
    build_account_context,
    run_web_assistant_turn,
    execute_assistant_action,
)

router = APIRouter()


class CreateSessionPayload(BaseModel):
    account_id: str
    title: Optional[str] = None


class ChatTurnPayload(BaseModel):
    account_id: str
    session_id: Optional[str] = None
    message: str
    mode: str = "seimbang"
    max_output_tokens: Optional[int] = None
    use_rag: Optional[bool] = None
    provider: Optional[str] = None
    model_name: Optional[str] = None


class ExecuteActionPayload(BaseModel):
    account_id: str
    message_id: str
    action_type: str
    payload: dict = {}


class CancelActionPayload(BaseModel):
    account_id: str
    message_id: str


@router.get("/context/{account_id}")
async def get_assistant_context(account_id: str):
    db = get_supabase()
    try:
        ctx = await build_account_context(account_id, query="ringkasan status akun", use_rag=False)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

    sess_res = (
        db.schema("threads")
        .from_("agent_web_sessions")
        .select("id, title, updated_at")
        .eq("account_id", account_id)
        .order("updated_at", desc=True)
        .limit(15)
        .execute()
    )
    sessions = sess_res.data or []
    active_sess_id = sessions[0]["id"] if sessions else None

    messages = []
    if active_sess_id:
        msg_res = (
            db.schema("threads")
            .from_("agent_web_messages")
            .select("id, session_id, role, content, action_payload, action_status, tokens_used, created_at")
            .eq("session_id", active_sess_id)
            .eq("account_id", account_id)
            .order("created_at", desc=False)
            .limit(40)
            .execute()
        )
        messages = msg_res.data or []

    return {
        "credit_balance": ctx["credit_balance"],
        "max_bulk": ctx["max_bulk"],
        "queue_count": ctx["queue_count"],
        "queue_preview": ctx["queue_preview"],
        "recent_logs": ctx["recent_logs"],
        "kb_titles": ctx["kb_titles"],
        "autopilot_active": ctx["autopilot_active"],
        "sessions": sessions,
        "active_session_id": active_sess_id,
        "messages": messages,
    }


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(session_id: str, account_id: str):
    db = get_supabase()
    res = (
        db.schema("threads")
        .from_("agent_web_messages")
        .select("id, session_id, role, content, action_payload, action_status, tokens_used, created_at")
        .eq("session_id", session_id)
        .eq("account_id", account_id)
        .order("created_at", desc=False)
        .limit(50)
        .execute()
    )
    return {"messages": res.data or []}


@router.post("/sessions")
async def create_session(payload: CreateSessionPayload):
    db = get_supabase()
    title = (payload.title or "").strip() or f"Sesi {datetime.now(timezone.utc).strftime('%d/%m %H:%M')}"
    ins = (
        db.schema("threads")
        .from_("agent_web_sessions")
        .insert({
            "id": str(uuid.uuid4()),
            "account_id": payload.account_id,
            "title": title[:80],
        })
        .execute()
    )
    if not ins.data:
        raise HTTPException(status_code=500, detail="Gagal membuat sesi baru")
    return {"session": ins.data[0]}


@router.post("/chat")
async def post_chat_turn(payload: ChatTurnPayload):
    msg_clean = (payload.message or "").strip()
    if not msg_clean:
        raise HTTPException(status_code=400, detail="Pesan tidak boleh kosong")

    db = get_supabase()
    session_id = payload.session_id
    if not session_id:
        s_ins = (
            db.schema("threads")
            .from_("agent_web_sessions")
            .insert({
                "id": str(uuid.uuid4()),
                "account_id": payload.account_id,
                "title": msg_clean[:48],
            })
            .execute()
        )
        session_id = s_ins.data[0]["id"]

    db.schema("threads").from_("agent_web_messages").insert({
        "id": str(uuid.uuid4()),
        "session_id": session_id,
        "account_id": payload.account_id,
        "role": "user",
        "content": msg_clean,
        "action_status": "none",
        "tokens_used": 0,
    }).execute()

    hist_res = (
        db.schema("threads")
        .from_("agent_web_messages")
        .select("role, content")
        .eq("session_id", session_id)
        .order("created_at", desc=False)
        .limit(8)
        .execute()
    )

    try:
        turn = await run_web_assistant_turn(
            account_id=payload.account_id,
            message=msg_clean,
            history=hist_res.data or [],
            mode=payload.mode,
            max_output_tokens=payload.max_output_tokens,
            use_rag_override=payload.use_rag,
            provider_override=payload.provider,
            model_override=payload.model_name,
        )
    except BillingError as be:
        raise HTTPException(status_code=402, detail=be.message)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    action_status = "pending" if turn["action"] else "none"
    ins_assistant = (
        db.schema("threads")
        .from_("agent_web_messages")
        .insert({
            "id": str(uuid.uuid4()),
            "session_id": session_id,
            "account_id": payload.account_id,
            "role": "assistant",
            "content": turn["reply"],
            "action_payload": turn["action"],
            "action_status": action_status,
            "tokens_used": turn["tokens_used"],
        })
        .execute()
    )

    db.schema("threads").from_("agent_web_sessions").update({
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", session_id).execute()

    return {
        "session_id": session_id,
        "message": ins_assistant.data[0] if ins_assistant.data else None,
        "tokens_used": turn["tokens_used"],
        "remaining_tokens": turn["remaining_tokens"],
    }


@router.post("/action/execute")
async def execute_action_endpoint(payload: ExecuteActionPayload):
    db = get_supabase()
    try:
        result = await execute_assistant_action(
            account_id=payload.account_id,
            action_type=payload.action_type,
            payload=payload.payload,
        )
    except ValueError as ve:
        db.schema("threads").from_("agent_web_messages").update({"action_status": "failed"}).eq("id", payload.message_id).execute()
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.schema("threads").from_("agent_web_messages").update({"action_status": "failed"}).eq("id", payload.message_id).execute()
        raise HTTPException(status_code=500, detail=str(e))

    db.schema("threads").from_("agent_web_messages").update({
        "action_status": "executed",
    }).eq("id", payload.message_id).eq("account_id", payload.account_id).execute()

    return {"status": "executed", **result}


@router.post("/action/cancel")
async def cancel_action_endpoint(payload: CancelActionPayload):
    db = get_supabase()
    db.schema("threads").from_("agent_web_messages").update({
        "action_status": "cancelled",
    }).eq("id", payload.message_id).eq("account_id", payload.account_id).execute()
    return {"status": "cancelled"}


class NotificationRulesPayload(BaseModel):
    account_id: str
    rules: list[dict]


class SendReportPayload(BaseModel):
    account_id: str
    event_key: str = "daily_dashboard_report"


@router.get("/notifications/{account_id}")
async def get_notifications(account_id: str):
    rules = get_account_notification_rules(account_id)
    db = get_supabase()
    logs_res = (
        db.schema("threads")
        .from_("telegram_notification_logs")
        .select("id, event_key, status, title, detail, created_at")
        .eq("account_id", account_id)
        .order("created_at", desc=True)
        .limit(15)
        .execute()
    )
    ag_res = (
        db.schema("threads")
        .from_("ai_agents")
        .select("telegram_enabled, telegram_chat_id, telegram_bot_token")
        .eq("account_id", account_id)
        .limit(1)
        .execute()
    )
    ag = ag_res.data[0] if ag_res.data else {}
    return {
        "connected": bool((ag.get("telegram_bot_token") or "").strip() and (ag.get("telegram_chat_id") or "").strip()),
        "telegram_enabled": bool(ag.get("telegram_enabled")),
        "chat_id": ag.get("telegram_chat_id") or "",
        "rules": rules,
        "logs": logs_res.data or [],
    }


@router.post("/notifications")
async def save_notifications(req: NotificationRulesPayload):
    updated = upsert_notification_rules(req.account_id, req.rules)
    return {"rules": updated}


@router.post("/notifications/send-report")
async def trigger_notification_report(req: SendReportPayload):
    if req.event_key == "daily_dashboard_report":
        res = await send_daily_dashboard_report(req.account_id, force=True)
        return res
    db = get_supabase()
    ag_res = (
        db.schema("threads")
        .from_("ai_agents")
        .select("telegram_bot_token, telegram_chat_id")
        .eq("account_id", req.account_id)
        .limit(1)
        .execute()
    )
    ag = ag_res.data[0] if ag_res.data else {}
    ok, msg, _ = await send_telegram_message(
        ag.get("telegram_bot_token") or "",
        ag.get("telegram_chat_id") or "",
        f"<b>Tes Notifikasi: {req.event_key}</b>\nPesan uji coba dari Ixiera berhasil dikirim.",
    )
    return {"sent": ok, "reason": msg}

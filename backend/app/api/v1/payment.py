import time
from fastapi import APIRouter, HTTPException, Header, Form
from pydantic import BaseModel
from app.services.rag import get_supabase
from app.core.config import PAID_DAYS, PLAN_CREDITS
from datetime import datetime, timedelta, timezone
from typing import Optional
import hashlib
import httpx
import os
import logging

router = APIRouter()
logger = logging.getLogger("uvicorn.error")

PLANS = {
    "starter": {"amount": 59000, "name": "Ixiera Starter (1 Bulan)", "code": "st"},
    "pro": {"amount": 99000, "name": "Ixiera Pro (1 Bulan)", "code": "pr"},
    "business": {"amount": 179000, "name": "Ixiera Business (1 Bulan)", "code": "bs"},
    "agency": {"amount": 249000, "name": "Ixiera Agency BYOK (1 Bulan)", "code": "ag"},
}

CODE_TO_PLAN = {
    "st": "starter",
    "pr": "pro",
    "bs": "business",
    "ag": "agency",
    "pc": "paid_credit",
    "pb": "paid_byok",
}

class CreateInvoiceRequest(BaseModel):
    plan_type: str
    payment_method: str = "M2"
    lang: str = "id"

def _md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()

def _get_user_from_header(db, authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing auth token")
    token = authorization.replace("Bearer ", "").strip()
    try:
        user_res = db.auth.get_user(token)
        if not user_res or not user_res.user:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_res.user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Auth failed: {str(e)}")

async def _send_resend_email(to_email: str, subject: str, html_body: str):
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    if not api_key or not to_email:
        return
    raw_from = os.getenv("RESEND_FROM_EMAIL", "").strip()
    from_addr = raw_from if "send.ixiera.online" in raw_from else "Ixiera <billing@send.ixiera.online>"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            res = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": from_addr,
                    "to": [to_email],
                    "subject": subject,
                    "html": html_body,
                },
            )
            if res.status_code >= 400:
                logger.warning(f"Resend payment email failed ({res.status_code}): {res.text}")
    except Exception as e:
        logger.warning(f"Resend payment email exception: {e}")

@router.post("/create-invoice")
async def create_invoice(payload: CreateInvoiceRequest, authorization: Optional[str] = Header(None)):
    db = get_supabase()
    user = _get_user_from_header(db, authorization)

    selected = PLANS.get(payload.plan_type)
    if not selected:
        raise HTTPException(status_code=400, detail="Paket tidak valid")

    merchant_code = os.getenv("DUITKU_MERCHANT_CODE", "").strip()
    api_key = os.getenv("DUITKU_API_KEY", "").strip()
    is_sandbox = os.getenv("DUITKU_ENV", "sandbox").strip().lower() == "sandbox"
    backend_url = os.getenv("PUBLIC_BACKEND_URL", "https://api.ixiera.online").rstrip("/")
    frontend_url = os.getenv("PUBLIC_FRONTEND_URL", "https://app.ixiera.online").rstrip("/")

    if not merchant_code or not api_key:
        raise HTTPException(status_code=500, detail="Konfigurasi Duitku belum diisi di server")

    uid_hex = str(user.id).replace("-", "")
    plan_code = selected["code"]
    merchant_order_id = f"IX-{uid_hex}-{plan_code}-{int(time.time())}"
    amount = selected["amount"]
    signature = _md5(f"{merchant_code}{merchant_order_id}{amount}{api_key}")
    customer_name = (user.email or "Ixiera User").split("@")[0]

    inquiry_url = (
        "https://sandbox.duitku.com/webapi/api/merchant/v2/inquiry"
        if is_sandbox
        else "https://passport.duitku.com/webapi/api/merchant/v2/inquiry"
    )

    req_body = {
        "merchantCode": merchant_code,
        "paymentAmount": amount,
        "paymentMethod": payload.payment_method,
        "merchantOrderId": merchant_order_id,
        "productDetails": selected["name"],
        "email": user.email or "user@ixiera.online",
        "customerVaName": customer_name,
        "customerDetail": {
            "firstName": customer_name,
            "email": user.email or "user@ixiera.online",
        },
        "callbackUrl": f"{backend_url}/api/v1/payment/callback",
        "returnUrl": f"{frontend_url}/invoice/{merchant_order_id}",
        "signature": signature,
        "expiryPeriod": 1440,
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(inquiry_url, json=req_body)
        data = res.json()

    if res.status_code != 200 or data.get("statusCode") != "00":
        logger.error(f"Duitku Inquiry Error: {data}")
        raise HTTPException(status_code=400, detail=data.get("statusMessage", "Gagal membuat invoice Duitku"))

    va_number = data.get("vaNumber") or ""
    payment_url = data.get("paymentUrl") or ""
    invoice_page_url = f"{frontend_url}/invoice/{merchant_order_id}"
    expires_at = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()

    try:
        db.schema("threads").from_("payment_invoices").insert({
            "order_id": merchant_order_id,
            "user_id": str(user.id),
            "plan_type": payload.plan_type,
            "payment_method": payload.payment_method,
            "va_number": va_number,
            "payment_url": payment_url,
            "amount": amount,
            "status": "pending",
            "expires_at": expires_at,
        }).execute()
    except Exception as db_err:
        logger.error(f"Failed saving payment_invoices: {db_err}")

    if user.email:
        is_en = str(payload.lang or "id").lower().startswith("en")
        plan_upper = payload.plan_type.upper()
        va_row_en = (
            f'<div style="margin-bottom:6px;"><b>Virtual Account / Payment Code:</b> '
            f'<span style="font-family:monospace;font-size:15px;font-weight:900;background:#fff;padding:2px 6px;border:1px solid #d4d4d8;border-radius:4px;">{va_number}</span></div>'
            if va_number else ""
        )
        va_row_id = (
            f'<div style="margin-bottom:6px;"><b>Nomor Virtual Account / Kode Bayar:</b> '
            f'<span style="font-family:monospace;font-size:15px;font-weight:900;background:#fff;padding:2px 6px;border:1px solid #d4d4d8;border-radius:4px;">{va_number}</span></div>'
            if va_number else ""
        )
        if is_en:
            subj = f"Payment Pending - Invoice {merchant_order_id}"
            html_pending = f"""
            <div style="font-family:Inter,Arial,sans-serif;max-width:520px;margin:0 auto;padding:24px;border:1px solid #e4e4e7;border-radius:12px;color:#111;">
              <div style="font-weight:900;font-size:18px;letter-spacing:-0.5px;margin-bottom:4px;">IXIERA</div>
              <div style="font-size:12px;color:#71717a;margin-bottom:20px;">Subscription Invoice · Awaiting Payment</div>
              <p style="font-size:14px;line-height:1.5;">Hi {customer_name}, your invoice for <b>Ixiera {plan_upper} (30 Days)</b> is ready.</p>
              <div style="background:#fafafa;border:1px solid #e4e4e7;border-radius:8px;padding:14px;margin:16px 0;font-size:13px;">
                <div style="margin-bottom:6px;"><b>Invoice No:</b> {merchant_order_id}</div>
                {va_row_en}
                <div style="margin-bottom:6px;"><b>Amount Due:</b> IDR {amount:,}</div>
                <div><b>Valid For:</b> 24 Hours</div>
              </div>
              <a href="{invoice_page_url}" style="display:inline-block;background:#111;color:#fff;text-decoration:none;padding:10px 18px;border-radius:8px;font-size:13px;font-weight:700;">Open Payment Page</a>
            </div>
            """
        else:
            subj = f"Menunggu Pembayaran - Invoice {merchant_order_id}"
            html_pending = f"""
            <div style="font-family:Inter,Arial,sans-serif;max-width:520px;margin:0 auto;padding:24px;border:1px solid #e4e4e7;border-radius:12px;color:#111;">
              <div style="font-weight:900;font-size:18px;letter-spacing:-0.5px;margin-bottom:4px;">IXIERA</div>
              <div style="font-size:12px;color:#71717a;margin-bottom:20px;">Tagihan Langganan Menunggu Pembayaran</div>
              <p style="font-size:14px;line-height:1.5;">Halo {customer_name}, tagihan untuk paket <b>Ixiera {plan_upper} (30 Hari)</b> telah dibuat.</p>
              <div style="background:#fafafa;border:1px solid #e4e4e7;border-radius:8px;padding:14px;margin:16px 0;font-size:13px;">
                <div style="margin-bottom:6px;"><b>No. Invoice:</b> {merchant_order_id}</div>
                {va_row_id}
                <div style="margin-bottom:6px;"><b>Total Tagihan:</b> Rp {amount:,}</div>
                <div><b>Masa Berlaku:</b> 24 Jam</div>
              </div>
              <a href="{invoice_page_url}" style="display:inline-block;background:#111;color:#fff;text-decoration:none;padding:10px 18px;border-radius:8px;font-size:13px;font-weight:700;">Buka Halaman Pembayaran</a>
            </div>
            """
        await _send_resend_email(user.email, subj, html_pending)

    return {
        "success": True,
        "merchantOrderId": merchant_order_id,
        "vaNumber": va_number,
        "paymentUrl": payment_url,
        "amount": amount,
        "expiresAt": expires_at,
    }

@router.get("/invoice/{order_id}")
async def get_invoice(order_id: str, authorization: Optional[str] = Header(None)):
    db = get_supabase()
    user = _get_user_from_header(db, authorization)

    res = (
        db.schema("threads")
        .from_("payment_invoices")
        .select("*")
        .eq("order_id", order_id)
        .eq("user_id", str(user.id))
        .limit(1)
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Invoice tidak ditemukan")

    inv = res.data[0]
    if inv.get("status") == "pending" and inv.get("expires_at"):
        try:
            exp_dt = datetime.fromisoformat(str(inv["expires_at"]).replace("Z", "+00:00"))
            if datetime.now(timezone.utc) > exp_dt:
                inv["status"] = "expired"
                db.schema("threads").from_("payment_invoices").update({"status": "expired"}).eq("order_id", order_id).execute()
        except ValueError:
            pass

    return {"invoice": inv}

@router.post("/callback")
async def duitku_callback(
    merchantCode: str = Form(...),
    amount: str = Form(...),
    merchantOrderId: str = Form(...),
    resultCode: str = Form(...),
    signature: str = Form(...),
):
    api_key = os.getenv("DUITKU_API_KEY", "").strip()
    expected_sig = _md5(f"{merchantCode}{amount}{merchantOrderId}{api_key}")

    if signature != expected_sig:
        logger.warning(f"Invalid Duitku signature for order {merchantOrderId}")
        raise HTTPException(status_code=400, detail="Invalid signature")

    if resultCode == "00":
        user_id = None
        plan_type = None
        if merchantOrderId.startswith("IX-"):
            parts = merchantOrderId.split("-")
            if len(parts) >= 4 and len(parts[1]) == 32:
                raw_uid = parts[1]
                user_id = f"{raw_uid[:8]}-{raw_uid[8:12]}-{raw_uid[12:16]}-{raw_uid[16:20]}-{raw_uid[20:]}"
                plan_type = CODE_TO_PLAN.get(parts[2])
        elif "--" in merchantOrderId:
            parts = merchantOrderId.split("--")
            if len(parts) >= 3:
                user_id = parts[1]
                plan_type = parts[2]

        if user_id and plan_type:
            db = get_supabase()
            now = datetime.now(timezone.utc)
            added_credits = PLAN_CREDITS.get(plan_type, 0)

            try:
                db.schema("threads").from_("payment_invoices").update({
                    "status": "paid",
                    "paid_at": now.isoformat(),
                }).eq("order_id", merchantOrderId).execute()
            except Exception as inv_err:
                logger.warning(f"Failed updating payment_invoices status: {inv_err}")

            accs = (
                db.schema("threads")
                .from_("threads_accounts")
                .select("id, plan_expires_at, credit_balance, created_at")
                .eq("user_id", user_id)
                .order("created_at", desc=False)
                .execute()
            )
            prof = (
                db.schema("threads")
                .from_("profiles")
                .select("plan_expires_at, credit_balance")
                .eq("id", user_id)
                .limit(1)
                .execute()
            )

            latest_exp = None
            current_balance = 0
            candidates = []

            for a in (accs.data or []):
                if a.get("plan_expires_at"):
                    candidates.append(a["plan_expires_at"])
                current_balance = max(current_balance, int(a.get("credit_balance") or 0))

            if prof.data:
                if prof.data[0].get("plan_expires_at"):
                    candidates.append(prof.data[0]["plan_expires_at"])
                current_balance = max(current_balance, int(prof.data[0].get("credit_balance") or 0))

            for exp_str in candidates:
                try:
                    dt = datetime.fromisoformat(exp_str.replace("Z", "+00:00"))
                    if latest_exp is None or dt > latest_exp:
                        latest_exp = dt
                except ValueError:
                    continue

            if latest_exp and latest_exp > now:
                new_exp = latest_exp + timedelta(days=PAID_DAYS)
                final_credits = (current_balance + added_credits) if added_credits > 0 else current_balance
            else:
                new_exp = now + timedelta(days=PAID_DAYS)
                final_credits = added_credits

            db.schema("threads").from_("profiles").update({
                "plan": plan_type,
                "plan_started_at": now.isoformat(),
                "plan_expires_at": new_exp.isoformat(),
                "credit_balance": final_credits,
                "pending_plan": None,
            }).eq("id", user_id).execute()

            if accs.data:
                primary_acc_id = accs.data[0]["id"]
                db.schema("threads").from_("threads_accounts").update({
                    "plan": plan_type,
                    "plan_started_at": now.isoformat(),
                    "plan_expires_at": new_exp.isoformat(),
                    "credit_balance": final_credits,
                    "pending_plan": None,
                }).eq("user_id", user_id).execute()

                db.schema("threads").from_("credit_ledger").insert({
                    "account_id": primary_acc_id,
                    "delta": added_credits,
                    "reason": "renewal_reset",
                    "note": f"Duitku paid {plan_type} ({merchantOrderId})",
                }).execute()

            try:
                u_info = db.auth.admin.get_user_by_id(user_id)
                u_email = getattr(getattr(u_info, "user", None), "email", None)
                if u_email:
                    amt_int = int(float(amount))
                    pln_upper = plan_type.upper()
                    html_paid = f"""
                    <div style="font-family:Inter,Arial,sans-serif;max-width:520px;margin:0 auto;padding:24px;border:1px solid #111;border-radius:12px;color:#111;">
                      <div style="margin-bottom:16px;">
                        <span style="font-weight:900;font-size:18px;">IXIERA</span>
                        <span style="background:#111;color:#fff;font-size:11px;font-weight:700;padding:3px 8px;border-radius:4px;margin-left:8px;">LUNAS / PAID</span>
                      </div>
                      <p style="font-size:14px;line-height:1.5;">Pembayaran Anda telah diterima. Paket <b>Ixiera {pln_upper}</b> sudah aktif otomatis selama <b>{PAID_DAYS} hari</b>.<br/><span style="color:#52525b;font-size:13px;">Your payment is confirmed and <b>Ixiera {pln_upper}</b> is now active for <b>{PAID_DAYS} days</b>.</span></p>
                      <div style="background:#fafafa;border:1px solid #e4e4e7;border-radius:8px;padding:14px;margin:16px 0;font-size:13px;">
                        <div style="margin-bottom:6px;"><b>No. Invoice:</b> {merchantOrderId}</div>
                        <div style="margin-bottom:6px;"><b>Paket / Plan:</b> Ixiera {pln_upper} ({PAID_DAYS} Days)</div>
                        <div style="margin-bottom:6px;"><b>Total Dibayar / Paid:</b> Rp {amt_int:,}</div>
                        <div><b>Status:</b> Aktif Otomatis / Active</div>
                      </div>
                      <a href="https://app.ixiera.online/invoice/{merchantOrderId}" style="display:inline-block;background:#111;color:#fff;text-decoration:none;padding:10px 18px;border-radius:8px;font-size:13px;font-weight:700;">Lihat Invoice / View Invoice</a>
                    </div>
                    """
                    await _send_resend_email(
                        u_email,
                        f"Pembayaran Berhasil / Payment Receipt - {merchantOrderId}",
                        html_paid,
                    )
            except Exception as mail_err:
                logger.warning(f"Failed sending paid receipt email: {mail_err}")

            logger.info(f"Duitku payment success: user={user_id}, plan={plan_type}, credits={final_credits}, order={merchantOrderId}")

    return "OK"

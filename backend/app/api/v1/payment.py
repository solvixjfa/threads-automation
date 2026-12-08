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

WIB = timezone(timedelta(hours=7))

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

METHOD_GUIDES = {
    "M2": {
        "label": "Mandiri Virtual Account",
        "id": [
            ("Livin' by Mandiri", [
                "Pilih menu <b>Bayar</b> > <b>Multipayment</b> (atau e-Commerce).",
                "Cari penyedia jasa <b>Duitku</b> atau masukkan 5 digit awal kode VA.",
                "Masukkan Nomor Virtual Account dan pastikan nominal sesuai, lalu konfirmasi dengan PIN.",
            ]),
            ("ATM Mandiri", [
                "Pilih <b>Bayar/Beli</b> > <b>Lainnya</b> > <b>Multi Payment</b>.",
                "Masukkan 5 digit kode perusahaan (awal nomor VA), lalu tekan <b>BENAR</b>.",
                "Masukkan seluruh Nomor Virtual Account, cek nominal, ketik <b>1</b> lalu tekan <b>YA</b>.",
            ]),
        ],
        "en": [
            ("Livin' by Mandiri", [
                "Select <b>Pay</b> > <b>Multipayment</b> (or e-Commerce).",
                "Search service provider <b>Duitku</b> or enter the first 5 digits of the VA.",
                "Enter the Virtual Account number, verify the amount, and confirm with your PIN.",
            ]),
            ("Mandiri ATM", [
                "Select <b>Pay/Buy</b> > <b>Others</b> > <b>Multi Payment</b>.",
                "Enter the 5-digit company code (VA prefix), then press <b>CORRECT</b>.",
                "Enter the full Virtual Account number, verify the amount, press <b>1</b> then <b>YES</b>.",
            ]),
        ],
    },
    "I1": {
        "label": "BNI Virtual Account",
        "id": [
            ("wondr / BNI Mobile Banking", [
                "Pilih menu <b>Transfer</b> > <b>Virtual Account Billing</b>.",
                "Masukkan Nomor Virtual Account pada tab Input Baru.",
                "Pastikan nama penerima <b>Ixiera</b> dan nominal sesuai, lalu masukkan password transaksi.",
            ]),
        ],
        "en": [
            ("wondr / BNI Mobile Banking", [
                "Select <b>Transfer</b> > <b>Virtual Account Billing</b>.",
                "Enter the Virtual Account number under New Input.",
                "Verify recipient <b>Ixiera</b> and amount, then enter your transaction password.",
            ]),
        ],
    },
    "BR": {
        "label": "BRI Virtual Account (BRIVA)",
        "id": [
            ("BRImo", [
                "Login ke aplikasi <b>BRImo</b>, pilih menu <b>Pembayaran</b> > <b>BRIVA</b>.",
                "Masukkan Nomor BRIVA dan klik <b>Lanjutkan</b>.",
                "Periksa nominal tagihan, klik <b>Bayar</b>, dan masukkan PIN BRImo.",
            ]),
        ],
        "en": [
            ("BRImo", [
                "Log in to <b>BRImo</b>, select <b>Payment</b> > <b>BRIVA</b>.",
                "Enter the BRIVA number and tap <b>Continue</b>.",
                "Verify the amount, tap <b>Pay</b>, and enter your BRImo PIN.",
            ]),
        ],
    },
    "BT": {
        "label": "Permata Virtual Account",
        "id": [
            ("PermataMobile X / Transfer Antar Bank", [
                "Pilih <b>Transfer Antar Bank (Realtime Online)</b> ke <b>Bank Permata (013)</b>.",
                "Masukkan Nomor Virtual Account sebagai rekening tujuan dan transfer sesuai nominal persis.",
            ]),
        ],
        "en": [
            ("PermataMobile X / Interbank Transfer", [
                "Select <b>Interbank Transfer (Realtime Online)</b> to <b>Bank Permata (013)</b>.",
                "Enter the Virtual Account number as destination account and transfer the exact amount.",
            ]),
        ],
    },
    "B1": {
        "label": "CIMB Niaga Virtual Account",
        "id": [
            ("OCTO Mobile", [
                "Pilih menu <b>Transfer</b> > <b>Transfer ke CIMB Niaga Lain</b>.",
                "Masukkan Nomor Virtual Account dan nominal tagihan, lalu konfirmasi dengan PIN.",
            ]),
        ],
        "en": [
            ("OCTO Mobile", [
                "Select <b>Transfer</b> > <b>Transfer to Other CIMB Niaga</b>.",
                "Enter the Virtual Account number and exact amount, then confirm with your PIN.",
            ]),
        ],
    },
    "FT": {
        "label": "Alfamart / Pegadaian / Pos Indonesia",
        "id": [
            ("Kasir Gerai Retail", [
                "Kunjungi gerai <b>Alfamart / Pegadaian / Pos Indonesia</b> terdekat.",
                "Sampaikan pembayaran merchant <b>Duitku / Finpay</b> dan tunjukkan Kode Pembayaran ke kasir.",
            ]),
        ],
        "en": [
            ("Retail Cashier", [
                "Visit the nearest <b>Alfamart / Pegadaian / Pos Indonesia</b> store.",
                "Request a <b>Duitku / Finpay</b> merchant payment and show the Payment Code to the cashier.",
            ]),
        ],
    },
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

def _build_guide_html(method_code: str, lang_key: str, va_number: str = "", amount: int = 0) -> str:
    va = va_number or "-"
    prefix = va[:5] if len(va) >= 5 else "89028"
    amt_id = f"Rp {amount:,}".replace(",", ".")
    amt_en = f"IDR {amount:,}"

    if method_code == "M2":
        sections = (
            [
                ("Cara Pembayaran melalui Livin’ by Mandiri", [
                    "Pilih menu <b>Bayar</b> > <b>e-Commerce</b> (atau <b>Multipayment</b>).",
                    f"Cari penyedia jasa <b>Duitku ({prefix})</b>.",
                    f"Masukkan nomor Virtual Account (MVA): <b>{va}</b>.",
                    f"Masukkan nominal pembayaran <b>{amt_id}</b> lalu klik <b>Lanjutkan</b>.",
                    "Pilih <b>Konfirmasi</b> untuk membayarkan tagihan dan cek status transaksi.",
                ]),
                ("Cara Pembayaran melalui Internet Banking Mandiri", [
                    "Login ke akun ibank Mandiri Anda dan klik menu <b>Multi Payment</b>.",
                    "Pilih Penyedia Jasa lalu pilih <b>Duitku</b>.",
                    f"Masukkan nomor Virtual Account <b>{va}</b> dan nominal pembayaran <b>{amt_id}</b> sesuai tagihan.",
                    "Pilih <b>Lanjutkan</b> jika nama dan perusahaan yang muncul sudah sesuai, lalu masukkan PIN Mandiri.",
                ]),
                ("Cara Pembayaran melalui ATM Mandiri", [
                    "Pilih <b>Pembayaran/Pembelian</b> > <b>Multi Payment</b>.",
                    f"Masukkan kode perusahaan <b>{prefix}</b> (5 digit pertama dari Virtual Account).",
                    f"Masukkan seluruh kode Virtual Account <b>{va}</b> dan nominal <b>{amt_id}</b>.",
                    "Cek rincian tagihan, jika sudah benar masukkan angka <b>1</b> lalu pilih <b>Ya</b>.",
                ]),
                ("Cara Pembayaran melalui Mobile Banking BCA", [
                    "Pilih menu <b>m-Transfer</b> > <b>Daftar Transfer - Antar Bank</b>.",
                    f"Masukkan nomor Virtual Account <b>{va}</b> pada kolom No. Rekening Tujuan dan pilih Bank tujuan <b>Mandiri – 008</b>, lalu tekan Kirim.",
                    "Pilih menu <b>Transfer - Antar Bank</b> > Bank Tujuan <b>Mandiri - 008</b>.",
                    f"Pilih nomor Virtual Account <b>{va}</b> yang sudah didaftarkan dan masukkan jumlah pembayaran <b>{amt_id}</b>.",
                ]),
                ("Cara Pembayaran melalui ATM Bersama / ATM Prima", [
                    "Masukkan kartu ke mesin ATM Bersama / Prima, pilih <b>Transaksi Lainnya</b> > <b>Transfer</b> > <b>Transfer ke Bank Lain</b>.",
                    f"Masukkan kode Bank Mandiri <b>008</b> dan nomor Virtual Account <b>{va}</b>.",
                    f"Masukkan nominal transfer <b>{amt_id}</b> sesuai tagihan, cek rincian di layar, lalu tekan <b>Ya</b>.",
                ]),
            ]
            if lang_key == "id"
            else [
                ("Transfer method via Livin’ by Mandiri", [
                    "Choose <b>Pay</b> menu > <b>e-Commerce</b> (or <b>Multipayment</b>).",
                    f"Find service provider <b>Duitku ({prefix})</b>.",
                    f"Insert Virtual Account (MVA) number: <b>{va}</b>.",
                    f"Insert Transfer Amount <b>{amt_en}</b> and click <b>Continue</b>.",
                    "Choose <b>Confirmation</b> to proceed with payment and check transaction status.",
                ]),
                ("Transfer method via Internet Banking Mandiri", [
                    "Log in to your ibank Mandiri account and click <b>Multi Payment</b>.",
                    "Choose Service Provider and select <b>Duitku</b>.",
                    f"Insert Virtual Account number <b>{va}</b> and payment amount <b>{amt_en}</b> according to the bill.",
                    "Choose <b>Continue</b> if the name and company displayed match, then insert your Mandiri PIN.",
                ]),
                ("Transfer method via ATM Mandiri", [
                    "Choose <b>Payment/Purchase</b> > <b>Multi Payment</b>.",
                    f"Insert company code <b>{prefix}</b> (first 5 digits of the Virtual Account).",
                    f"Insert full Virtual Account code <b>{va}</b> and nominal amount <b>{amt_en}</b>.",
                    "Check the details first; if correct, insert number <b>1</b> then select <b>Yes</b>.",
                ]),
                ("Transfer method via Mobile Banking BCA", [
                    "Choose <b>m-Transfer</b> > <b>Transfer List - Interbank</b>.",
                    f"Enter Virtual Account number <b>{va}</b> as Destination Account and select Destination Bank <b>Mandiri – 008</b>, then click Send.",
                    "Choose <b>Transfer - Interbank</b> > Destination Bank <b>Mandiri - 008</b>.",
                    f"Choose the registered Virtual Account number <b>{va}</b> and enter payment amount <b>{amt_en}</b>.",
                ]),
                ("Transfer method via ATM Bersama / ATM Prima", [
                    "Insert card into ATM Bersama / Prima, choose <b>Other Transactions</b> > <b>Transfer</b> > <b>Transfer to Other Bank</b>.",
                    f"Insert Bank Mandiri code <b>008</b> and Virtual Account number <b>{va}</b>.",
                    f"Insert transfer amount <b>{amt_en}</b>, confirm details on screen, and press <b>Yes</b>.",
                ]),
            ]
        )
        blocks = []
        for title, steps in sections:
            li_html = "".join(f"<li style='margin-bottom:4px;'>{s}</li>" for s in steps)
            blocks.append(
                f"<div style='margin-top:12px;'>"
                f"<div style='font-size:12px;font-weight:700;color:#111;margin-bottom:4px;'>{title}</div>"
                f"<ol style='margin:0;padding-left:18px;font-size:12px;color:#3f3f46;line-height:1.5;'>{li_html}</ol>"
                f"</div>"
            )
        return "".join(blocks)

    guide = METHOD_GUIDES.get(method_code)
    if not guide:
        return ""
    blocks = []
    for title, steps in guide.get(lang_key, []):
        li_html = "".join(f"<li style='margin-bottom:4px;'>{s} (VA: <b>{va}</b>)</li>" for s in steps)
        blocks.append(
            f"<div style='margin-top:12px;'>"
            f"<div style='font-size:12px;font-weight:700;color:#111;margin-bottom:4px;'>{title}</div>"
            f"<ol style='margin:0;padding-left:18px;font-size:12px;color:#3f3f46;line-height:1.5;'>{li_html}</ol>"
            f"</div>"
        )
    return "".join(blocks)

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
    now_utc = datetime.now(timezone.utc)
    exp_utc = now_utc + timedelta(hours=24)
    expires_at = exp_utc.isoformat()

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
        method_label = METHOD_GUIDES.get(payload.payment_method, {}).get("label", payload.payment_method)
        created_wib = now_utc.astimezone(WIB).strftime("%d %b %Y, %H:%M WIB")
        deadline_wib = exp_utc.astimezone(WIB).strftime("%d %b %Y, %H:%M WIB")
        guide_id_html = _build_guide_html(payload.payment_method, "id", va_number, amount)
        guide_en_html = _build_guide_html(payload.payment_method, "en", va_number, amount)

        subj = f"Informasi Pembayaran {method_label} - {merchant_order_id}"
        html_pending = f"""
        <div style="font-family:Inter,Arial,sans-serif;max-width:560px;margin:0 auto;padding:24px;border:1px solid #e4e4e7;border-radius:14px;color:#111;background:#fff;">
          <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e4e4e7;padding-bottom:14px;margin-bottom:16px;">
            <div>
              <div style="font-weight:900;font-size:18px;letter-spacing:-0.5px;">IXIERA</div>
              <div style="font-size:11px;color:#71717a;">[ENGLISH VERSION ON THE BOTTOM OF THE EMAIL]</div>
            </div>
            <span style="background:#fef3c7;color:#92400e;font-size:10px;font-weight:800;padding:4px 8px;border-radius:999px;">MENUNGGU PEMBAYARAN</span>
          </div>

          <p style="font-size:13px;line-height:1.5;margin:0 0 12px;">Halo <b>{customer_name}</b>,<br/>Berikut rincian tagihan langganan Ixiera yang perlu Anda selesaikan:</p>

          <table style="width:100%;border-collapse:collapse;background:#fafafa;border:1px solid #e4e4e7;border-radius:10px;font-size:12px;margin-bottom:16px;">
            <tr><td style="padding:8px 12px;color:#52525b;">Tujuan Pembayaran</td><td style="padding:8px 12px;font-weight:700;">{selected["name"]}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Metode Pembayaran</td><td style="padding:8px 12px;font-weight:700;">{method_label}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Tanggal Pembuatan</td><td style="padding:8px 12px;">{created_wib}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Batas Akhir Bayar</td><td style="padding:8px 12px;font-weight:700;color:#b45309;">{deadline_wib}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Kode Virtual Account</td><td style="padding:8px 12px;"><span style="font-family:monospace;font-size:15px;font-weight:900;background:#fff;padding:3px 8px;border:1px solid #111;border-radius:5px;">{va_number or "-"}</span></td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Jumlah Pembayaran</td><td style="padding:8px 12px;font-weight:900;font-size:14px;">Rp {amount:,}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Order ID</td><td style="padding:8px 12px;font-family:monospace;font-size:11px;">{merchant_order_id}</td></tr>
          </table>

          <a href="{invoice_page_url}" style="display:inline-block;background:#111;color:#fff;text-decoration:none;padding:11px 20px;border-radius:8px;font-size:13px;font-weight:700;">Buka Halaman Pembayaran & Cek Status</a>

          {guide_id_html}

          <hr style="border:none;border-top:1px dashed #d4d4d8;margin:24px 0;"/>

          <p style="font-size:13px;line-height:1.5;margin:0 0 12px;">Hi <b>{customer_name}</b>,<br/>Here are the details for your Ixiera subscription invoice:</p>

          <table style="width:100%;border-collapse:collapse;background:#fafafa;border:1px solid #e4e4e7;border-radius:10px;font-size:12px;margin-bottom:16px;">
            <tr><td style="padding:8px 12px;color:#52525b;">Payment To</td><td style="padding:8px 12px;font-weight:700;">{selected["name"]}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Payment Method</td><td style="padding:8px 12px;font-weight:700;">{method_label}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Pay Before</td><td style="padding:8px 12px;font-weight:700;color:#b45309;">{deadline_wib}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Virtual Account Code</td><td style="padding:8px 12px;"><span style="font-family:monospace;font-size:15px;font-weight:900;background:#fff;padding:3px 8px;border:1px solid #111;border-radius:5px;">{va_number or "-"}</span></td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Total Payment</td><td style="padding:8px 12px;font-weight:900;font-size:14px;">IDR {amount:,}</td></tr>
            <tr><td style="padding:8px 12px;color:#52525b;">Order ID</td><td style="padding:8px 12px;font-family:monospace;font-size:11px;">{merchant_order_id}</td></tr>
          </table>

          {guide_en_html}

          <p style="font-size:11px;color:#71717a;margin-top:20px;border-top:1px solid #e4e4e7;padding-top:12px;">
            Ixiera Billing · <a href="https://app.ixiera.online" style="color:#111;">app.ixiera.online</a> · Need help? Contact support@ixiera.online
          </p>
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
                    exp_wib = new_exp.astimezone(WIB).strftime("%d %b %Y, %H:%M WIB")
                    html_paid = f"""
                    <div style="font-family:Inter,Arial,sans-serif;max-width:560px;margin:0 auto;padding:24px;border:1px solid #111;border-radius:14px;color:#111;background:#fff;">
                      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e4e4e7;padding-bottom:14px;margin-bottom:16px;">
                        <span style="font-weight:900;font-size:18px;">IXIERA</span>
                        <span style="background:#111;color:#fff;font-size:10px;font-weight:800;padding:4px 10px;border-radius:999px;">LUNAS / PAID</span>
                      </div>
                      <p style="font-size:13px;line-height:1.5;">Pembayaran Anda telah diterima. Paket <b>Ixiera {pln_upper}</b> sudah aktif otomatis selama <b>{PAID_DAYS} hari</b>.<br/><span style="color:#52525b;font-size:12px;">Your payment is confirmed and <b>Ixiera {pln_upper}</b> is now active for <b>{PAID_DAYS} days</b>.</span></p>
                      <table style="width:100%;border-collapse:collapse;background:#fafafa;border:1px solid #e4e4e7;border-radius:10px;font-size:12px;margin:16px 0;">
                        <tr><td style="padding:8px 12px;color:#52525b;">No. Invoice</td><td style="padding:8px 12px;font-family:monospace;font-size:11px;">{merchantOrderId}</td></tr>
                        <tr><td style="padding:8px 12px;color:#52525b;">Paket / Plan</td><td style="padding:8px 12px;font-weight:700;">Ixiera {pln_upper} ({PAID_DAYS} Days)</td></tr>
                        <tr><td style="padding:8px 12px;color:#52525b;">Aktif Hingga / Valid Until</td><td style="padding:8px 12px;font-weight:700;">{exp_wib}</td></tr>
                        <tr><td style="padding:8px 12px;color:#52525b;">Total Dibayar / Paid</td><td style="padding:8px 12px;font-weight:900;font-size:14px;">Rp {amt_int:,}</td></tr>
                      </table>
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

# Arsitektur Sistem Ixiera

Ixiera menggunakan arsitektur *hybrid* multi-layanan yang memisahkan antarmuka pengguna, pemrosesan AI berat, tugas latar belakang, dan transaksi pembayaran.

## 1. Frontend & Admin Portal (`/frontend` — Cloudflare Pages)
- Melayani dua hostname dari satu codebase Vue 3 + Vite:
  - **`app.ixiera.online`**: Dashboard pengguna, Composer, Bulk Generator, Repurpose, Queue, Trending, Smart Inbox, Deep Analytics, Pricing, Checkout, Invoice, dan Profile/Billing.
  - **`admin.ixiera.online`**: Router otomatis mengarahkan ke `/admin/crm` untuk manajemen user, CRM leads, live chat berbasis rule + handoff admin, template, dan analitik internal.
- Berkomunikasi langsung dengan **Supabase** (Auth & query data dengan RLS) dan **Backend FastAPI** (`https://api.ixiera.online`).

## 2. Landing Page (`/landing` — Cloudflare Pages)
- Situs pemasaran statis/SPA di **`ixiera.online`** dengan lokalisasi penuh `ID/EN`, matriks harga 4-tier + Trial, blog/playbook, serta halaman kebijakan publik (`/privacy`, `/terms`, `/data-deletion`).

## 3. Backend Python (`/backend` — Render)
- **FastAPI Entrypoint (`backend/main.py`)**: Menggabungkan seluruh router `/api/v1/*`:
  - `agent.py` & `assistant.py`: Eksekusi AI Agent dan Slash Commands.
  - `analytics.py`: Analisis *Best Time*, *Hook*, *Length*, *Sentiment*, dan clustering topik (`scikit-learn` TF-IDF + KMeans).
  - `rag.py`: Embedding dan pencarian vektor dokumen `brand_knowledge`.
  - `queue.py`, `history.py`, `trending.py`, `threads_extra.py`: Manajemen jadwal, histori, riset tren, dan fitur tambahan Threads.
  - `payment.py`: Integrasi Duitku Payment Gateway v2 (`/create-invoice`, `/callback`, status invoice) dan pengiriman email tagihan bilingual via Resend (`billing@send.ixiera.online`).
  - `admin.py`, `chat.py`, `leads.py`: Endpoint khusus CRM admin, live chat, dan pengelolaan leads.
- **Background Worker (`backend/app/workers/replies.py`)**: Polling komentar/mention baru, klasifikasi niat/spam menggunakan Groq, pembuatan draf balasan berbasis RAG, dan publikasi otomatis sesuai batas per jam.

## 4. Supabase (Database, Auth, Edge Functions)
- **PostgreSQL (`schema: threads`)**: Menyimpan data akun, konten, metrik, saldo kredit token, log auto-reply, dan invoice pembayaran dengan kebijakan Row Level Security (RLS).
- **Deno Edge Functions (`supabase/functions/`)**:
  - `threads-oauth-start` & `threads-oauth-callback`: Alur otorisasi OAuth Threads.
  - `threads-webhook` & `threads-data-deletion`: Penerima webhook real-time dan kepatuhan penghapusan data Meta.
  - `worker-publish`, `worker-metrics`, `worker-token-refresh`: Cron/worker ringan untuk publikasi terjadwal, sinkronisasi metrik, dan perpanjangan token Meta.
  - `generate-post`, `score-draft`, `auto-reply-engine`, `get-analytics`, `get-best-time`, `get-worker-status`, `admin-health`, `admin-manage-queue`, `cleanup-storage`, `delete-account`.

## 5. Alur Kredit AI & BYOK
1. User memiliki satu profil terpadu (`threads.profiles`) yang diwariskan ke seluruh akun Threads terhubung (`threads.threads_accounts`) melalui trigger `inherit_user_plan_on_insert()`.
2. Jika user mengaktifkan **BYOK** (`custom_gemini_key` / `custom_groq_key`), permintaan AI langsung memakai API key milik user tanpa memotong `credit_balance`.
3. Jika memakai kredit server, backend memanggil RPC `threads.spend_credits()` (dan `threads.refund_credits()` jika generasi gagal).

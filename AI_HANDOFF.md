# IXIERA — SINGLE SOURCE OF TRUTH (ARCHITECTURE, RULES & AI HANDOFF)

Dokumen ini adalah rujukan utama (*Single Source of Truth*) untuk memahami arsitektur sistem, kontrak data, aturan desain, dan alur pengembangan **Ixiera** bagi pemilik proyek maupun AI collaborator.

---

## 1. TOPOLOGI PRODUKSI & INFRASTRUKTUR

| Layer | Hostname / Lokasi | Direktori Repo | Platform Hosting | Keterangan |
| :--- | :--- | :--- | :--- | :--- |
| **Landing & Blog** | `https://ixiera.online` | `/landing` | Cloudflare Pages | Marketing site bilingual (`ID`/`EN`), pricing matrix, blog, legal pages |
| **Web Application** | `https://app.ixiera.online` | `/frontend` | Cloudflare Pages | Aplikasi utama pengguna (Dashboard, AI Content, Inbox, Analytics, Billing) |
| **Admin & CRM** | `https://admin.ixiera.online` | `/frontend` (`/admin/*`) | Cloudflare Pages | Portal internal (CRM, Live Chat, Email Leads, Users, Templates, Analytics) |
| **Backend API** | `https://api.ixiera.online` | `/backend` | Render | Python 3.12 FastAPI + Background Worker (`replies.py`) |
| **Database & Auth** | Supabase (`schema: threads`) | `/supabase/migrations` | Supabase | PostgreSQL + `pgvector` + RLS + RPC |
| **Edge Functions** | Supabase Functions | `/supabase/functions` | Supabase (Deno) | OAuth Threads, Webhook Meta, Cron Publish/Metrics/Token Refresh |
| **DNS & Email** | `send.ixiera.online` | — | Cloudflare + Resend | Transactional billing email dari `billing@send.ixiera.online` (`ap-northeast-1`) |
| **Payment Gateway** | Duitku PG v2 | `backend/app/api/v1/payment.py` | Duitku | VA (`008` Mandiri, `009` BNI, `002` BRI, `013` Permata, `022` CIMB) & Retail |

---

## 2. ATURAN KERAS CODEBASE (WAJIB DIPATUHI)

1. **Strict Monochrome UI (Dark & Light Mode):**
   - Seluruh antarmuka memakai CSS variables tema (`--bg`, `--surface`, `--surface-2`, `--line`, `--text`, `--muted`, `--faint`).
   - **DILARANG** merusak kontras hitam-putih tema dark/light mode.
   - **Pengecualian Warna:** Logo sponsor marquee (**Google Gemini** & **Groq**) serta **logo bank / gerai retail** (`BankLogo.vue`) di `/checkout` dan `/invoice/:orderId` sengaja memakai warna asli demi kejelasan visual pengguna.
2. **Bilingual Localization (`vue-i18n`):**
   - Seluruh copywriting publik, aplikasi inti, dan email tagihan wajib mendukung **Bahasa Indonesia (`id`)** dan **Inggris (`en`)**.
3. **Meta App Review & Policy Guardrails:**
   - **DILARANG** menulis klaim *"Official Meta API"* atau *"API Resmi Meta"* di copywriting publik. Gunakan *"Threads API"* atau *"Login aman via Meta"*.
   - **Auto-Reply strictly INBOUND:** Hanya membalas komentar di postingan milik sendiri dan `@mentions` publik (wajib menghormati mode Review Manual, batas per jam, dan Kill Switch).
   - **Trending & Keyword Search:** Hanya digunakan untuk riset ide dan penyusunan konten orisinal pengguna, **bukan** untuk outbound auto-comment ke postingan orang lain.
4. **Aturan Database & Schema:**
   - Semua tabel aplikasi wajib berada di schema **`threads`** (bukan `public`) dan dilindungi kebijakan Row Level Security (RLS).
   - Saat menambah fitur baru yang butuh penyimpanan persisten, gunakan tabel terpisah setelah mengaudit skema yang sudah ada.
5. **Workflow Pengembangan Mobile (Termux):**
   - Pemilik mengembangkan langsung dari Android via Termux (tanpa menjalankan dev server lokal).
   - **DILARANG** menjalankan `git push` otomatis tanpa persetujuan eksplisit pemilik setelah meninjau `git status` / `git diff`.

---

## 3. SISTEM PAKET, KREDIT AI & BILLING (4-TIER + TRIAL)

### Matriks Paket Langganan
| Plan ID | Nama Paket | Harga | Durasi | Kuota Kredit AI | Maks Akun Threads |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `trial` | **Trial** | Rp 0 | 7 Hari | 50 kredit | 1 akun |
| `starter` | **Starter** | Rp 59.000 | 30 Hari | 100 kredit | 2 akun |
| `pro` | **Pro** | Rp 99.000 | 30 Hari | 250 kredit | 5 akun |
| `business` | **Business** | Rp 179.000 | 30 Hari | 600 kredit | 15 akun |
| `agency` | **Agency BYOK** | Rp 249.000 | 30 Hari | Unlimited (via BYOK) | 50 akun |

### Mekanisme Kredit, BYOK & Multi-Akun
- **Pewarisan Paket (`inherit_user_plan_on_insert`):** Satu akun user (`threads.profiles`) mewariskan tier paket, `plan_expires_at`, `credit_balance`, dan BYOK keys ke seluruh akun Threads terhubung (`threads.threads_accounts`).
- **BYOK (Bring Your Own Key):** User dapat mengisi `custom_gemini_key` dan/atau `custom_groq_key` di `/profile/ai` (tab *API Keys BYOK*). Selama BYOK aktif, generasi AI memakai API key user tanpa memotong `credit_balance` server.
- **Alur Pembayaran (Hostinger-Style Multi-Page):**
  1. User memilih paket di `/pricing` → diarahkan ke `/checkout?plan=<plan_id>`.
  2. Frontend memanggil `POST /api/v1/payment/create-invoice` → Backend membuat transaksi ke Duitku PG v2, menyimpan record ke `threads.payment_invoices`, dan mengirim email tagihan bilingual via Resend (`billing@send.ixiera.online`).
  3. User diarahkan ke `/invoice/:orderId` yang menampilkan hitung mundur batas bayar WIB, Kode Bank (`008`/`009`/`002`/`013`/`022`), nomor VA terformat 4-digit, panduan pembayaran dinamis, tombol fallback ke `passport.duitku.com`, serta auto-polling status setiap beberapa detik.
  4. Saat pembayaran sukses, Duitku memanggil `POST /api/v1/payment/callback` → Backend memverifikasi signature MD5, menandai `paid`, mengaktifkan paket 30 hari + mengisi saldo kredit pada `threads.profiles` & seluruh `threads.threads_accounts`, serta mengirim email konfirmasi pembayaran lunas.

---

## 4. PETA ARSITEKTUR DIREKTORI & MODUL KUNCI

### Backend (`/backend`)
- `backend/main.py` — Entrypoint FastAPI, konfigurasi CORS (`ixiera.online`, `app.ixiera.online`, `admin.ixiera.online`), dan registrasi router `/api/v1/*`.
- `backend/app/api/v1/`:
  - `payment.py` — Duitku checkout, invoice status, webhook callback, email Resend billing.
  - `rag.py` — AI Content Planner, Repurpose, Score Draft, Improve, Knowledge Base embedding (`pgvector`).
  - `agent.py` & `assistant.py` — AI Agent, Bulk Generate, Slash Commands, Telegram notifier.
  - `analytics.py` — Best Time, Hook, Length, Sentiment, Topic Clustering (`scikit-learn` TF-IDF + KMeans).
  - `queue.py`, `history.py`, `trending.py`, `threads_extra.py` — Manajemen antrean post, histori, riset tren, lokasi, & mentions.
  - `admin.py`, `chat.py`, `leads.py` — Manajemen user, kredit, live chat rule-based + handoff admin, & email leads.
- `backend/app/workers/replies.py` — Worker background untuk polling komentar/mentions, klasifikasi niat/spam (Groq), dan eksekusi auto-reply.

### Frontend (`/frontend`)
- `frontend/src/router/index.ts` — Routing utama & pemisahan otomatis `app.ixiera.online` vs `admin.ixiera.online`.
- `frontend/src/config/pricing.ts` & `frontend/src/data/paymentCatalog.ts` — Sumber kebenaran spesifikasi 4-tier paket, kode bank, dan panduan pembayaran VA/Retail.
- `frontend/src/views/`:
  - `PricingView.vue`, `CheckoutView.vue`, `InvoiceView.vue` — Alur penuh pemilihan paket, checkout, dan invoice.
  - `settings/ProfileLayout.vue` & `settings/AiView.vue` — Menu profil dengan navigasi **Paket & Tagihan** (sub-tab: *Plan & Quota*, *Invoices*, *API Keys BYOK*).
  - `admin/*` — Halaman CRM, Live Chat, Email Leads, Users, Templates, dan Analytics.

### Supabase (`/supabase`)
- `supabase/migrations/` — Migrasi skema database dari `p0_initial_schema` hingga `four_tier_pricing_and_token_credits` + `payment_invoices`.
- `supabase/functions/` — Edge Functions Deno untuk `threads-oauth-start`, `threads-oauth-callback`, `threads-webhook`, `threads-data-deletion`, `worker-publish`, `worker-metrics`, `worker-token-refresh`, dll.

---

## 5. REFERENSI DOKUMEN PENDAMPING
- `ARCHITECTURE_AUTO.md` — Daftar otomatis seluruh Environment Variables, Tabel Database, RPC, dan Full API Endpoints yang diekstrak langsung dari kode sumber.
- `README.md` — Ringkasan produk, tech stack, dan panduan deployment.
- `docs/ARCHITECTURE.md`, `docs/DATABASE.md`, `docs/DECISIONS.md` — Dokumentasi teknis mendalam.

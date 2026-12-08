# Ixiera — Threads Automation & Intelligence

Ixiera adalah platform SaaS all-in-one untuk kreator, agensi, dan bisnis dalam mengelola, menjadwalkan, menganalisis, dan mengotomatisasi akun Threads. Dibangun dengan arsitektur *hybrid* yang memisahkan Frontend SPA, Landing Page, Backend AI Worker, dan Database/Edge Functions.

## 🌐 Domain & Topologi Produksi

| Surface | URL Produksi | Direktori | Hosting |
| :--- | :--- | :--- | :--- |
| **Marketing / Landing** | `https://ixiera.online` | `/landing` | Cloudflare Pages |
| **Web Application** | `https://app.ixiera.online` | `/frontend` | Cloudflare Pages |
| **Admin & CRM Portal** | `https://admin.ixiera.online` | `/frontend` (`/admin/*`) | Cloudflare Pages |
| **Backend API & Worker** | `https://api.ixiera.online` | `/backend` | Render |
| **Database & Edge Functions** | Supabase (`threads` schema) | `/supabase` | Supabase |

## 🚀 Fitur Utama

- **AI Content Planner & Bulk Generator**: Menyusun rencana konten 3 hari ke depan dan batch postingan berbasis histori serta Brand Knowledge (RAG).
- **Smart Inbox & Auto-Reply**: Klasifikasi komentar masuk (Spam, Toxic, Question, General) dengan mode Review Manual (HITL) maupun Full Auto serta Kill Switch.
- **Repurpose Engine**: Mengubah postingan lama berkinerja tinggi menjadi variasi angle baru.
- **Deep Analytics**: Analisis *Best Time to Post*, performa *Hook*, panjang karakter, sentimen, dan *Topic Clustering* (TF-IDF + KMeans).
- **AI Agent & Slash Commands**: Asisten AI interaktif di dalam aplikasi untuk eksekusi aksi cepat.
- **Billing & Checkout Terintegrasi (Duitku PG)**: Halaman `/checkout` & `/invoice/:orderId` dengan Virtual Account (Mandiri, BNI, BRI, Permata, CIMB Niaga), gerai retail (Alfamart, Pegadaian, Pos Indonesia), kode bank, dan email tagihan bilingual via Resend.
- **BYOK (Bring Your Own Key)**: Dukungan API Key Google Gemini / Groq milik pengguna sendiri tanpa memotong saldo kredit server.
- **Multi-Bahasa (`ID` / `EN`) & Monochrome UI**: Tema hitam-putih kontras tinggi (Dark & Light Mode) dengan lokalisasi penuh Bahasa Indonesia dan Inggris.

## 🛠️ Tech Stack

- **Frontend & Landing**: Vue 3, Vite, TypeScript, TailwindCSS, Pinia, Vue Router, Vue-i18n (`Cloudflare Pages`).
- **Backend API & Worker**: Python 3.12, FastAPI, Scikit-Learn, Google GenAI SDK, Groq SDK (`Render`).
- **Database & Auth**: Supabase PostgreSQL (`schema: threads`), `pgvector` (RAG), Row Level Security (RLS).
- **Edge Functions**: Deno TypeScript (`threads-oauth-*`, `threads-webhook`, `worker-publish`, `worker-metrics`, `worker-token-refresh`, dll.).
- **Payments & Transactional Email**: Duitku Payment Gateway v2 + Resend (`billing@send.ixiera.online`).

## 📁 Struktur Direktori

```text
.
├── backend/              # Python FastAPI, AI services, Duitku billing, background reply worker
├── frontend/             # Vue 3 Web App (app.ixiera.online) & Admin CRM (admin.ixiera.online)
├── landing/              # Vue 3 Marketing & Blog site (ixiera.online)
├── supabase/             # SQL migrations, rollbacks, dan Deno Edge Functions
├── docs/                 # Dokumentasi arsitektur, skema database, dan catatan keputusan teknis
├── AI_HANDOFF.md         # Panduan standar codebase & aturan pengembangan untuk AI collaborator
├── ARCHITECTURE_AUTO.md  # Laporan audit otomatis env vars, tabel DB, dan endpoint API
└── audit.sh              # Skrip audit struktur & statistik kode repository
```

## ⚙️ Environment Variables

### Backend (`/backend/.env`)
- `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`
- `GEMINI_API_KEY`, `GROQ_API_KEY`
- `DUITKU_MERCHANT_CODE`, `DUITKU_API_KEY`, `DUITKU_BASE_URL`, `DUITKU_CALLBACK_URL`, `DUITKU_RETURN_URL`
- `RESEND_API_KEY`, `RESEND_FROM_EMAIL`
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (notifikasi sistem/admin)

### Frontend (`/frontend/.env`) & Landing (`/landing/.env`)
- `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_API_BASE_URL`

## 🚀 Alur Deployment

1. **Database**: Jalankan migrasi SQL di `supabase/migrations/` secara berurutan pada Supabase SQL Editor.
2. **Backend (`api.ixiera.online`)**: Auto-deploy dari branch `main` di **Render** (Root Directory: `backend`, Dockerfile / `main.py`).
3. **Frontend & Landing**: Auto-deploy dari branch `main` di **Cloudflare Pages** (`frontend` → `app.ixiera.online` & `admin.ixiera.online`; `landing` → `ixiera.online`).
4. **Edge Functions**: Deploy melalui GitHub Actions / Supabase CLI (`supabase/functions/*`).

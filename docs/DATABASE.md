# Skema Database (Supabase — Schema `threads`)

Seluruh tabel utama aplikasi berada di dalam schema `threads` dengan perlindungan Row Level Security (RLS).

## 1. Tabel Akun, Paket & Kredit
- **`profiles`**: Profil utama user (`plan`, `plan_started_at`, `plan_expires_at`, `credit_balance`, `pending_plan`, `custom_gemini_key`, `custom_groq_key`, `role`).
- **`threads_accounts`**: Akun Threads yang terhubung milik user (token Meta, batas akun sesuai tier, pewarisan paket otomatis via trigger `inherit_user_plan_on_insert()`).
- **`credit_ledger`**: Buku besar mutasi penambahan, pemakaian, dan refund kredit AI.
- **`payment_invoices`**: Riwayat tagihan Duitku PG (`order_id`, `user_id`, `plan_id`, `amount`, `payment_method`, `va_number`, `payment_url`, `status`, `expires_at`, `paid_at`).

## 2. Tabel Konten, Penjadwalan & Inbox
- **`posts`**: Arsip postingan Threads yang disinkronkan dari Meta API.
- **`scheduled_posts`**: Antrean postingan terjadwal (`pending`, `published`, `failed`).
- **`replies`**: Komentar masuk dan `@mentions` publik dari Threads.
- **`auto_reply_logs`**: Riwayat pemrosesan dan balasan AI (`pending`, `sent`, `skipped`).
- **`auto_reply_settings`**: Konfigurasi mode balasan (HITL / Full Auto), persona/tone, batas balasan per jam, dan Kill Switch.

## 3. Tabel AI, RAG & Analitik
- **`brand_knowledge`**: Basis pengetahuan brand dengan kolom vektor `embedding` (`pgvector`) untuk pencarian semantik.
- **`content_scores`**: Hasil penilaian kualitas draf konten.
- **`post_metrics`**: Snapshot performa per postingan (`views`, `likes`, `replies`, `reposts`, `quotes`).
- **`account_insights_daily`**: Agregasi pertumbuhan pengikut dan tayangan harian akun.

## 4. Tabel Pendukung, CRM & Audit
- **`keyword_watches`** & **`keyword_results`**: Pemantauan kata kunci untuk riset ide konten.
- **`notifications`**: Notifikasi in-app untuk pengguna.
- **`oauth_states`**: State sementara untuk validasi alur OAuth Meta Threads.
- **`api_call_logs`** & **`audit_logs`**: Pencatatan panggilan API dan log aktivitas sistem.

## 5. Daftar Paket & Batas Akun (`get_plan_account_limit`)
- `trial`: 7 hari, Rp 0, 50 kredit, maks **1** akun Threads.
- `starter`: 30 hari, Rp 59.000, 100 kredit, maks **2** akun Threads.
- `pro`: 30 hari, Rp 99.000, 250 kredit, maks **5** akun Threads.
- `business`: 30 hari, Rp 179.000, 600 kredit, maks **15** akun Threads.
- `agency`: 30 hari, Rp 249.000, Unlimited AI (BYOK), maks **50** akun Threads.

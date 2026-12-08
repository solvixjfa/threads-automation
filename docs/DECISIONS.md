# Technical Decisions Log

Catatan keputusan arsitektur dan pemilihan teknologi utama pada pengembangan Ixiera.

## 1. Pemisahan FastAPI (Render) dan Supabase Edge Functions (Deno)
- **Edge Functions (Deno/TS)**: Dipilih untuk endpoint yang membutuhkan respons instan dan kedekatan langsung dengan database/auth seperti OAuth callback Meta, webhook real-time, dan cron sinkronisasi ringan.
- **FastAPI (Python di Render)**: Dipilih untuk tugas AI, pemrosesan embedding RAG, *topic clustering* (`scikit-learn`), worker polling jangka panjang, dan orkestrasi billing Duitku + email Resend tanpa batas timeout serverless yang ketat.

## 2. Migrasi Hosting ke Cloudflare Pages & Render
- Frontend (`/frontend`) dan Landing (`/landing`) di-host di **Cloudflare Pages** untuk distribusi CDN global berlatensi rendah dan integrasi langsung dengan DNS Cloudflare (`ixiera.online`, `app.ixiera.online`, `admin.ixiera.online`).
- Backend API (`/backend`) di-host di **Render** (`api.ixiera.online`) dengan dukungan container Docker dan worker background yang stabil.

## 3. Arsitektur Billing & Checkout Multi-Halaman (Hostinger-Style)
- Alur pemilihan paket dipisahkan menjadi `/pricing` → `/checkout` → `/invoice/:orderId` dan tercatat di `threads.payment_invoices`.
- Sistem menggunakan siklus 30 hari non-auto-renewing melalui Duitku Payment Gateway v2 (Virtual Account & Retail) dengan halaman invoice mandiri (dilengkapi kode bank, VA terformat 4 digit, panduan bayar dinamis, auto-polling status, serta tautan fallback ke `passport.duitku.com`) dan email tagihan bilingual dari `billing@send.ixiera.online`.

## 4. Pewarisan Paket Multi-Akun & Dukungan BYOK Mandiri
- Seluruh akun Threads di bawah satu `user_id` mewarisi tier paket dan masa aktif yang sama melalui trigger database `inherit_user_plan_on_insert()`.
- Pengguna dengan API Key Gemini/Groq sendiri (BYOK) dapat tetap menjalankan fitur AI tanpa pemotongan saldo kredit server.

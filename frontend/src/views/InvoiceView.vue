<template>
  <div class="max-w-3xl mx-auto p-4 sm:p-6 space-y-5 theme-bg theme-text min-h-screen">
    <!-- Top Header -->
    <div class="flex items-center justify-between gap-3 pb-4 divider">
      <div class="flex items-center gap-3">
        <RouterLink to="/pricing" class="px-3 py-1.5 rounded-lg border theme-border theme-bg-sec text-xs font-bold hover:opacity-80">
          ← {{ isEn ? 'Back' : 'Kembali' }}
        </RouterLink>
        <div>
          <div class="text-[11px] font-mono theme-text-muted">{{ orderId }}</div>
          <h1 class="text-base sm:text-lg font-bold tracking-tight">
            {{ isEn ? 'Payment Invoice' : 'Tagihan Pembayaran' }}
          </h1>
        </div>
      </div>
      <button type="button" @click="toggleLang" class="text-[11px] font-mono font-bold px-2.5 py-1 rounded-lg border theme-border theme-bg-sec hover:opacity-80">
        {{ isEn ? 'EN' : 'ID' }}
      </button>
    </div>

    <div v-if="loading" class="text-center py-14 text-sm theme-text-muted animate-pulse">
      {{ isEn ? 'Loading invoice...' : 'Memuat tagihan...' }}
    </div>

    <div v-else-if="!invoice" class="card p-6 border theme-border text-center space-y-3">
      <div class="text-sm font-bold">{{ isEn ? 'Invoice not found' : 'Invoice tidak ditemukan' }}</div>
      <RouterLink to="/pricing" class="btn btn-primary inline-block px-4 py-2 text-xs font-bold">
        {{ isEn ? 'Go to Pricing' : 'Ke Halaman Paket' }}
      </RouterLink>
    </div>

    <template v-else>
      <!-- STATUS PAID (LUNAS) -->
      <div v-if="invoice.status === 'paid'" class="card p-6 border-2 border-emerald-500 space-y-4 text-center">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 text-xs font-bold">
          ✓ {{ isEn ? 'PAYMENT CONFIRMED' : 'PEMBAYARAN BERHASIL' }}
        </div>
        <h2 class="text-xl font-black">Ixiera {{ planSpec.label }} (30 {{ isEn ? 'Days' : 'Hari' }})</h2>
        <p class="text-xs theme-text-muted max-w-md mx-auto">
          {{ isEn
            ? 'Your subscription and AI token quota have been activated automatically.'
            : 'Langganan dan kuota token AI Anda telah aktif secara otomatis.' }}
        </p>
        <div class="pt-2 flex justify-center gap-3">
          <RouterLink to="/dashboard" class="btn btn-primary px-5 py-2.5 text-xs font-bold">
            {{ isEn ? 'Open Dashboard' : 'Buka Dashboard' }}
          </RouterLink>
          <RouterLink to="/pricing" class="px-4 py-2.5 rounded-lg border theme-border text-xs font-bold">
            {{ isEn ? 'View Plan' : 'Lihat Paket' }}
          </RouterLink>
        </div>
      </div>

      <!-- STATUS PENDING / EXPIRED -->
      <template v-else>
        <!-- Banner Batas Waktu -->
        <div class="card p-4 border theme-border flex flex-wrap items-center justify-between gap-3">
          <div>
            <div class="text-[11px] uppercase tracking-wider font-bold theme-text-muted">
              {{ invoice.status === 'expired'
                ? (isEn ? 'Invoice Expired' : 'Tagihan Kedaluwarsa')
                : (isEn ? 'Pay Before' : 'Bayar Sebelum') }}
            </div>
            <div class="text-sm font-bold mt-0.5">{{ formattedDeadline }}</div>
          </div>
          <div class="text-right">
            <div class="text-[11px] theme-text-muted">{{ isEn ? 'Order Summary' : 'Ringkasan Pesanan' }}</div>
            <div class="text-xs font-bold">Ixiera {{ planSpec.label }} (30 {{ isEn ? 'Days' : 'Hari' }})</div>
          </div>
        </div>

        <!-- Kartu Utama Virtual Account (Ala Hostinger) -->
        <div class="card p-5 sm:p-6 border-2 border-black dark:border-white space-y-5 shadow-md">
          <div class="flex items-center justify-between gap-3 pb-4 divider">
            <div class="flex items-center gap-3">
              <BankLogo :code="invoice.payment_method" :wide="invoice.payment_method === 'FT'" />
              <div>
                <div class="text-xs font-bold uppercase tracking-wider">{{ methodSpec.shortName }}</div>
                <div class="text-[11px] theme-text-muted">{{ methodSpec.name }}</div>
              </div>
            </div>
            <span
              class="text-[10px] font-bold uppercase px-2.5 py-1 rounded-full"
              :class="invoice.status === 'expired' ? 'bg-red-500/15 text-red-500' : 'bg-amber-500/15 text-amber-600 dark:text-amber-400'"
            >
              {{ invoice.status === 'expired' ? (isEn ? 'Expired' : 'Kedaluwarsa') : (isEn ? 'Awaiting Payment' : 'Menunggu Pembayaran') }}
            </span>
          </div>

          <!-- Kode Bank (Khusus Virtual Account, ala Duitku) -->
          <div v-if="methodSpec.bankCode" class="space-y-1.5">
            <div class="text-xs theme-text-muted">
              {{ isEn ? 'Bank Code' : 'Kode Bank' }} ({{ methodSpec.shortName }})
            </div>
            <div class="flex items-center justify-between gap-3 p-3 rounded-xl border theme-border theme-bg-sec">
              <span class="font-mono text-lg sm:text-xl font-black tracking-wider select-all">
                {{ methodSpec.bankCode }}
              </span>
              <button
                type="button"
                @click="copyText(methodSpec.bankCode, 'bank')"
                class="px-3 py-1.5 rounded-lg text-xs font-bold border theme-border hover:opacity-80 shrink-0"
              >
                {{ copiedField === 'bank' ? (isEn ? 'Copied ✓' : 'Tersalin ✓') : (isEn ? 'Copy' : 'Salin') }}
              </button>
            </div>
          </div>

          <!-- Nomor VA -->
          <div v-if="invoice.va_number" class="space-y-1.5">
            <div class="text-xs theme-text-muted">
              {{ isEn ? 'Virtual Account / Payment Code' : 'Nomor Virtual Account / Kode Bayar' }}
            </div>
            <div class="flex items-center justify-between gap-3 p-3 rounded-xl border theme-border theme-bg-sec">
              <span class="font-mono text-lg sm:text-2xl font-black tracking-wider select-all">
                {{ formattedVaNumber }}
              </span>
              <button
                v-if="invoice.va_number"
                type="button"
                @click="copyText(invoice.va_number, 'va')"
                class="px-3 py-1.5 rounded-lg text-xs font-bold bg-black text-white dark:bg-white dark:text-black shrink-0"
              >
                {{ copiedField === 'va' ? (isEn ? 'Copied ✓' : 'Tersalin ✓') : (isEn ? 'Copy' : 'Salin') }}
              </button>
            </div>
          </div>

                    <!-- Gambar QRIS Langsung -->
          <div v-if="invoice.payment_method === 'SP' && invoice.qr_string && invoice.status === 'pending'" class="flex flex-col items-center gap-3 p-4 rounded-xl border theme-border bg-white">
            <img
              :src="`https://api.qrserver.com/v1/create-qr-code/?size=280x280&data=${encodeURIComponent(invoice.qr_string)}`"
              alt="QRIS Code"
              class="w-60 h-60 sm:w-64 sm:h-64 rounded-lg"
            />
            <p class="text-[11px] text-zinc-600 text-center">
              {{ isEn ? 'Scan with GoPay, OVO, DANA, ShopeePay, or any M-Banking app' : 'Scan dengan GoPay, OVO, DANA, ShopeePay, atau aplikasi M-Banking apa saja' }}
            </p>
          </div>

          <!-- Tombol Buka Halaman QRIS / E-Wallet Duitku -->
          <a
            v-if="(invoice.payment_method === 'SP' || invoice.payment_method === 'OV' || !invoice.va_number) && invoice.payment_url && invoice.status === 'pending'"
            :href="invoice.payment_url"
            target="_blank"
            rel="noopener"
            class="block w-full text-center py-3 rounded-xl text-sm font-black bg-black text-white dark:bg-white dark:text-black hover:opacity-90 transition"
          >
            {{ invoice.payment_method === 'SP'
              ? (isEn ? 'Open QRIS Code' : 'Buka Kode QRIS')
              : (isEn ? 'Pay Now' : 'Bayar Sekarang') }}
          </a>

          <!-- Detail Nama VA & Nominal -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
            <div class="p-3 rounded-xl border theme-border theme-bg-sec">
              <div class="text-[11px] theme-text-muted">{{ isEn ? 'Virtual Account Name' : 'Nama Virtual Account' }}</div>
              <div class="text-sm font-bold mt-0.5">Ixiera</div>
            </div>
            <div class="p-3 rounded-xl border theme-border theme-bg-sec flex items-center justify-between gap-2">
              <div>
                <div class="text-[11px] theme-text-muted">{{ isEn ? 'Amount to Pay' : 'Nominal yang akan dibayarkan' }}</div>
                <div class="text-base font-black mt-0.5">{{ formattedAmount }}</div>
              </div>
              <button
                type="button"
                @click="copyText(String(invoice.amount), 'amt')"
                class="px-2.5 py-1 rounded border theme-border text-[11px] font-bold hover:opacity-80"
              >
                {{ copiedField === 'amt' ? '✓' : (isEn ? 'Copy' : 'Salin') }}
              </button>
            </div>
          </div>

          <!-- Peringatan Keamanan -->
          <div class="p-3 rounded-xl border theme-border bg-amber-500/5 text-xs space-y-1">
            <div class="font-bold">{{ isEn ? 'Protect Yourself from Fraud' : 'Lindungi Diri Anda dari Penipuan' }}</div>
            <p class="text-[11px] theme-text-muted leading-relaxed">
              {{ isEn
                ? 'Ensure the merchant name (Ixiera), payment amount, and Virtual Account number match before confirming your transfer.'
                : 'Pastikan nama merchant (Ixiera), jumlah pembayaran, dan nomor Virtual Account sudah sesuai sebelum melanjutkan pembayaran.' }}
            </p>
          </div>
        </div>

        <!-- Tab Panduan Pembayaran Dinamis (Ala Hostinger) -->
        <div v-if="instructionTabs.length" class="card p-5 border theme-border space-y-4">
          <div class="flex flex-wrap gap-2 border-b theme-border pb-3">
            <button
              v-for="tab in instructionTabs"
              :key="tab.key"
              type="button"
              @click="activeTab = tab.key"
              class="px-3 py-1.5 rounded-lg text-xs font-bold transition"
              :class="activeTab === tab.key
                ? 'bg-black text-white dark:bg-white dark:text-black'
                : 'theme-bg-sec border theme-border hover:opacity-80'"
            >
              {{ tab.label }}
            </button>
          </div>

          <ol class="space-y-2.5 text-xs leading-relaxed list-decimal list-inside">
            <li v-for="(step, idx) in activeSteps" :key="idx" class="theme-text">
              <span>{{ step }}</span>
            </li>
          </ol>
        </div>

        <!-- Link Halaman Resmi Duitku (Opsional / Alternatif) -->
        <div v-if="invoice?.payment_url && invoice?.status === 'pending'" class="card p-4 border theme-border flex items-center justify-between gap-3 text-xs">
          <div class="theme-text-muted">
            {{ isEn ? 'Prefer official Duitku checkout page?' : 'Ingin melihat halaman tagihan resmi Duitku?' }}
          </div>
          <a
            :href="invoice.payment_url"
            target="_blank"
            rel="noopener noreferrer"
            class="px-3 py-1.5 rounded-lg border theme-border font-bold hover:opacity-80 shrink-0"
          >
            {{ isEn ? 'Duitku Page ↗' : 'Halaman Duitku ↗' }}
          </a>
        </div>

        <!-- Footer Auto-Update Info & Action -->
        <div class="card p-4 border theme-border flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
          <div class="theme-text-muted text-center sm:text-left">
            {{ isEn
              ? 'Once completed, this invoice updates automatically (usually within seconds).'
              : 'Setelah transaksi selesai, status invoice ini akan ter-update secara otomatis.' }}
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <button type="button" @click="fetchInvoice(true)" class="px-3 py-2 rounded-lg border theme-border font-bold hover:opacity-80">
              {{ isEn ? 'Check Status' : 'Cek Status' }}
            </button>
            <RouterLink to="/pricing" class="btn btn-primary px-4 py-2 font-bold">
              {{ isEn ? 'Done' : 'Selesai' }}
            </RouterLink>
          </div>
        </div>
      </template>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import { supabase } from '../lib/supabase'
import { useNotify } from '../composables/useNotify'
import { useAccountStore } from '../stores/accounts'
import { PLAN_CATALOG, getMethodByCode } from '../data/paymentCatalog'
import BankLogo from '../components/BankLogo.vue'

const route = useRoute()
const router = useRouter()
const accountStore = useAccountStore()
const { showToast } = useNotify()

const orderId = computed(() => String(route.params.orderId || ''))
const loading = ref(true)
const invoice = ref<any>(null)
const activeTab = ref('mobile')
const copiedField = ref('')
let pollTimer: number | undefined

const detectInitialEn = () => {
  const saved = localStorage.getItem('ixiera_lang') || localStorage.getItem('lang') || ''
  if (saved) return saved.toLowerCase().startsWith('en')
  return (navigator.language || '').toLowerCase().startsWith('en')
}
const isEn = ref(detectInitialEn())
const toggleLang = () => {
  isEn.value = !isEn.value
  localStorage.setItem('ixiera_lang', isEn.value ? 'en' : 'id')
}

const planSpec = computed(() => {
  const key = String(invoice.value?.plan_type || 'pro').toLowerCase()
  return PLAN_CATALOG[key] || PLAN_CATALOG.pro
})

const methodSpec = computed(() => getMethodByCode(String(invoice.value?.payment_method || 'M2')))
const instructionTabs = computed(() => methodSpec.value.instructions || [])

const formattedVaNumber = computed(() => {
  const raw = String(invoice.value?.va_number || '').trim()
  if (!raw) return '-'
  return raw.replace(/(.{4})/g, '$1 ').trim()
})

const formattedAmount = computed(() => {
  const amt = Number(invoice.value?.amount || 0)
  return isEn.value ? `IDR ${amt.toLocaleString('id-ID')}` : `Rp ${amt.toLocaleString('id-ID')}`
})

const formattedDeadline = computed(() => {
  if (!invoice.value?.expires_at) return '-'
  const dt = new Date(invoice.value.expires_at)
  return dt.toLocaleString(isEn.value ? 'en-US' : 'id-ID', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
})

const activeSteps = computed(() => {
  const tab = instructionTabs.value.find((t) => t.key === activeTab.value) || instructionTabs.value[0]
  if (!tab) return []
  const va = invoice.value?.va_number || '-'
  return isEn.value ? tab.stepsEn(va, formattedAmount.value) : tab.stepsId(va, formattedAmount.value)
})

const API_BASE = (import.meta.env.VITE_API_URL || 'https://api.ixiera.online').replace(/[/]$/, '')

async function fetchInvoice(manual = false) {
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.access_token) {
      router.replace('/login')
      return
    }
    const res = await fetch(`${API_BASE}/api/v1/payment/invoice/${encodeURIComponent(orderId.value)}`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
    if (!res.ok) {
      if (manual) showToast(isEn.value ? 'Invoice not found' : 'Invoice tidak ditemukan', 'error')
      return
    }
    const data = await res.json()
    invoice.value = data.invoice

    if (instructionTabs.value.length && !instructionTabs.value.some((t) => t.key === activeTab.value)) {
      activeTab.value = instructionTabs.value[0].key
    }

    if (invoice.value?.status === 'paid') {
      if (pollTimer) window.clearInterval(pollTimer)
      await accountStore.fetchAccounts()
      if (manual) showToast(isEn.value ? 'Payment confirmed!' : 'Pembayaran sudah lunas!', 'success')
    } else if (manual) {
      showToast(isEn.value ? 'Still awaiting payment' : 'Masih menunggu pembayaran', 'info')
    }
  } finally {
    loading.value = false
  }
}

async function copyText(text: string, field: string) {
  try {
    await navigator.clipboard.writeText(text)
    copiedField.value = field
    showToast(isEn.value ? 'Copied!' : 'Tersalin!', 'success')
    setTimeout(() => { copiedField.value = '' }, 2000)
  } catch {
    showToast(isEn.value ? 'Failed to copy' : 'Gagal menyalin', 'error')
  }
}

onMounted(async () => {
  await fetchInvoice(false)
  pollTimer = window.setInterval(() => {
    if (invoice.value?.status === 'pending') {
      fetchInvoice(false)
    }
  }, 6000)
})

onUnmounted(() => {
  if (pollTimer) window.clearInterval(pollTimer)
})
</script>

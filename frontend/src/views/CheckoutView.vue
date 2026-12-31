<template>
  <div class="max-w-5xl mx-auto p-4 sm:p-6 space-y-6 theme-bg theme-text min-h-screen">
    <div class="flex items-center justify-between gap-4 pb-4 divider">
      <div class="flex items-center gap-3">
        <RouterLink to="/pricing" class="px-3 py-1.5 rounded-lg border theme-border theme-bg-sec text-xs font-bold hover:opacity-80 transition">
          ← {{ isEn ? 'Change Plan' : 'Ubah Paket' }}
        </RouterLink>
        <div>
          <h1 class="text-lg sm:text-xl font-bold tracking-tight">{{ isEn ? 'Checkout & Payment' : 'Checkout & Pembayaran' }}</h1>
          <p class="text-xs theme-text-muted">{{ isEn ? 'Select payment method to generate your invoice' : 'Pilih metode pembayaran untuk membuat invoice' }}</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <button type="button" @click="toggleLang" class="text-[11px] font-mono font-bold px-2.5 py-1 rounded-lg border theme-border theme-bg-sec hover:opacity-80">
          {{ isEn ? 'EN' : 'ID' }}
        </button>
        <span class="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono px-2.5 py-1 rounded-full border theme-border theme-bg-sec">
          <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> SSL · Duitku
        </span>
      </div>
    </div>

    <div v-if="loading" class="text-center py-12 text-sm theme-text-muted animate-pulse">
      {{ isEn ? 'Loading order details...' : 'Memuat detail pesanan...' }}
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <div class="lg:col-span-7 space-y-5">
        <div class="card p-4 border theme-border flex items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">{{ isEn ? 'Account' : 'Akun Penerima' }}</div>
            <div class="text-sm font-semibold truncate">{{ userEmail }}</div>
          </div>
          <span class="text-[11px] px-2.5 py-1 rounded border theme-border theme-bg-sec font-mono shrink-0">
            Plan: {{ currentPlan.toUpperCase() }}
          </span>
        </div>

        <!-- Virtual Account -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-sm font-bold">{{ isEn ? 'Virtual Account Transfer' : 'Transfer Virtual Account' }}</h2>
              <p class="text-[11px] theme-text-muted">{{ isEn ? 'Automatic confirmation within seconds (24/7)' : 'Konfirmasi otomatis dalam hitungan detik (24 jam)' }}</p>
            </div>
            <span class="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">
              {{ isEn ? 'Instant' : 'Instan' }}
            </span>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <button
              v-for="m in vaMethods"
              :key="m.code"
              type="button"
              :disabled="isProcessing"
              @click="selectedMethod = m.code"
              class="p-3 rounded-xl border text-left flex items-center justify-between gap-3 transition-all"
              :class="selectedMethod === m.code ? 'border-black dark:border-white bg-black/5 dark:bg-white/10 shadow-sm' : 'theme-border theme-bg-sec hover:opacity-90'"
            >
              <div class="flex items-center gap-3 min-w-0">
                <BankLogo :code="m.code" />
                <div class="min-w-0">
                  <div class="text-xs font-bold truncate">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5 truncate">{{ isEn ? m.descEn : m.descId }}</p>
                </div>
              </div>
              <span class="w-4 h-4 rounded-full border flex items-center justify-center shrink-0" :class="selectedMethod === m.code ? 'border-black dark:border-white' : 'theme-border'">
                <span v-if="selectedMethod === m.code" class="w-2 h-2 rounded-full bg-black dark:bg-white"></span>
              </span>
            </button>
          </div>
        </div>

        <!-- Retail -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3">
          <div>
            <h2 class="text-sm font-bold">{{ isEn ? 'Retail Outlets / Cash' : 'Gerai Retail / Tunai' }}</h2>
            <p class="text-[11px] theme-text-muted">{{ isEn ? 'Pay at cashier using your payment code' : 'Bayar di kasir menggunakan kode pembayaran' }}</p>
          </div>
          <button
            v-for="m in retailMethods"
            :key="m.code"
            type="button"
            :disabled="isProcessing"
            @click="selectedMethod = m.code"
            class="w-full p-3 rounded-xl border text-left flex items-center justify-between gap-3 transition-all"
            :class="selectedMethod === m.code ? 'border-black dark:border-white bg-black/5 dark:bg-white/10 shadow-sm' : 'theme-border theme-bg-sec hover:opacity-90'"
          >
            <div class="flex items-center gap-3 min-w-0">
              <BankLogo :code="m.code" wide />
              <div class="min-w-0">
                <div class="text-xs font-bold">{{ m.name }}</div>
                <p class="text-[10px] theme-text-muted mt-0.5">{{ isEn ? m.descEn : m.descId }}</p>
              </div>
            </div>
            <span class="w-4 h-4 rounded-full border flex items-center justify-center shrink-0" :class="selectedMethod === m.code ? 'border-black dark:border-white' : 'theme-border'">
              <span v-if="selectedMethod === m.code" class="w-2 h-2 rounded-full bg-black dark:bg-white"></span>
            </span>
          </button>
        </div>

        <!-- QRIS (Aktif) -->
        <div v-if="qrisMethods.length" class="card p-4 sm:p-5 border-2 border-black dark:border-white space-y-3">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-sm font-bold">QRIS (Semua E-Wallet & M-Banking)</h2>
              <p class="text-[11px] theme-text-muted mt-0.5">{{ isEn ? 'Instant scan via GoPay, OVO, DANA, ShopeePay & M-Banking' : 'Scan instan via GoPay, OVO, DANA, ShopeePay & M-Banking' }}</p>
            </div>
            <span class="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">Instan</span>
          </div>
          <div class="grid grid-cols-1 gap-2.5">
            <button
              v-for="m in qrisMethods"
              :key="m.code"
              type="button"
              @click="selectedMethod = m.code"
              class="p-3 rounded-xl border text-left transition flex items-center justify-between gap-2.5"
              :class="selectedMethod === m.code ? 'border-black dark:border-white bg-black/5 dark:bg-white/5 ring-1 ring-black dark:ring-white' : 'theme-border theme-bg-sec hover:opacity-90'"
            >
              <div class="flex items-center gap-3 min-w-0">
                <BankLogo :code="m.code" />
                <div class="min-w-0">
                  <div class="text-xs font-bold">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5">{{ isEn ? m.descEn : m.descId }}</p>
                </div>
              </div>
              <span class="w-4 h-4 rounded-full border flex items-center justify-center shrink-0" :class="selectedMethod === m.code ? 'border-black dark:border-white' : 'theme-border'">
                <span v-if="selectedMethod === m.code" class="w-2 h-2 rounded-full bg-black dark:bg-white"></span>
              </span>
            </button>
          </div>
        </div>

        <!-- Coming Soon -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3 opacity-80">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold">E-Wallet (Direct)</h2>
            <span class="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full border theme-border">Coming Soon</span>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div v-for="m in comingSoonMethods" :key="m.code" class="p-3 rounded-xl border theme-border theme-bg-sec flex items-center justify-between gap-2.5 cursor-not-allowed opacity-70">
              <div class="flex items-center gap-3 min-w-0">
                <BankLogo :code="m.code" />
                <div class="min-w-0">
                  <div class="text-xs font-bold truncate">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5 truncate">{{ isEn ? m.descEn : m.descId }}</p>
                </div>
              </div>
              <span class="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded border theme-border shrink-0">Soon</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Ringkasan Order -->
      <div class="lg:col-span-5 lg:sticky lg:top-6">
        <div class="card p-5 border-2 border-black dark:border-white space-y-4 shadow-lg">
          <div class="flex items-center justify-between pb-3 divider">
            <span class="text-xs font-bold uppercase tracking-wider theme-text-muted">{{ isEn ? 'Order Summary' : 'Ringkasan Pesanan' }}</span>
            <span class="text-[11px] font-mono font-bold px-2 py-0.5 rounded bg-black text-white dark:bg-white dark:text-black">{{ isEn ? '30 Days' : '30 Hari' }}</span>
          </div>

          <div class="space-y-2">
            <div class="flex items-start justify-between gap-2">
              <div>
                <h3 class="text-base font-bold">Ixiera {{ selectedPlanInfo.label }}</h3>
                <p class="text-xs theme-text-muted">{{ isEn ? '1-Month Subscription (30 Days)' : 'Langganan 1 Bulan (30 Hari)' }}</p>
              </div>
              <span class="text-sm font-bold">Rp {{ selectedPlanInfo.amount.toLocaleString('id-ID') }}</span>
            </div>
            <ul class="pt-2 space-y-1.5 text-xs theme-text-muted">
              <li class="flex items-center gap-2">✓ <span>{{ isEn ? selectedPlanInfo.tokensEn : selectedPlanInfo.tokensId }}</span></li>
              <li class="flex items-center gap-2">✓ <span>{{ isEn ? 'Up to' : 'Maksimal' }} <b>{{ selectedPlanInfo.accounts }} {{ isEn ? 'Threads Accounts' : 'Akun Threads' }}</b></span></li>
              <li class="flex items-center gap-2">✓ <span>Autopilot, Bulk AI, Smart Inbox & Analytics</span></li>
            </ul>
          </div>

          <div class="pt-3 border-t theme-border space-y-2 text-xs">
            <div class="flex justify-between theme-text-muted">
              <span>{{ isEn ? 'Selected Method' : 'Metode Dipilih' }}</span>
              <span class="font-semibold theme-text">{{ selectedMethodSpec.name }}</span>
            </div>
            <div class="flex justify-between theme-text-muted">
              <span>{{ isEn ? 'Gateway Fee' : 'Biaya Admin Gateway' }}</span>
              <span class="text-emerald-600 dark:text-emerald-400 font-semibold">{{ isEn ? 'Rp 0 (Covered by Ixiera)' : 'Rp 0 (Ditanggung Ixiera)' }}</span>
            </div>
          </div>

          <div class="pt-3 border-t theme-border flex items-baseline justify-between">
            <span class="text-sm font-bold">{{ isEn ? 'Total Due' : 'Total Pembayaran' }}</span>
            <div class="text-right">
              <div class="text-2xl font-black tracking-tight">Rp {{ selectedPlanInfo.amount.toLocaleString('id-ID') }}</div>
              <div class="text-[10px] theme-text-muted">{{ isEn ? 'Final price · Valid 24 hours' : 'Harga final · Berlaku 24 jam' }}</div>
            </div>
          </div>

          <button type="button" @click="submitCheckout" :disabled="isProcessing" class="btn btn-primary w-full py-3 text-sm font-bold">
            {{ isProcessing
              ? (isEn ? 'Creating Invoice...' : 'Membuat Invoice...')
              : `${isEn ? 'Continue to Payment' : 'Lanjut Pembayaran'} · Rp ${selectedPlanInfo.amount.toLocaleString('id-ID')}` }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import { supabase } from '../lib/supabase'
import { useNotify } from '../composables/useNotify'
import { useAccountStore } from '../stores/accounts'
import { PLAN_CATALOG, PAYMENT_METHODS, getMethodByCode } from '../data/paymentCatalog'
import BankLogo from '../components/BankLogo.vue'

const route = useRoute()
const router = useRouter()
const accountStore = useAccountStore()
const { showToast } = useNotify()

const loading = ref(true)
const isProcessing = ref(false)
const userEmail = ref('')
const currentPlan = ref('free')
const selectedMethod = ref('SP')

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

const planKey = computed(() => {
  const q = String(route.query.plan || 'pro').toLowerCase()
  return PLAN_CATALOG[q] ? q : 'pro'
})
const selectedPlanInfo = computed(() => PLAN_CATALOG[planKey.value])
const vaMethods = computed(() => PAYMENT_METHODS.filter((m) => m.category === 'va'))
const retailMethods = computed(() => PAYMENT_METHODS.filter((m) => m.category === 'retail'))
const qrisMethods = computed(() => PAYMENT_METHODS.filter(m => m.category === 'qris'))
const comingSoonMethods = computed(() => PAYMENT_METHODS.filter((m) => m.category === 'coming_soon'))
const selectedMethodSpec = computed(() => getMethodByCode(selectedMethod.value))

const API_BASE = (import.meta.env.VITE_API_URL || 'https://api.ixiera.online').replace(/[/]$/, '')

onMounted(async () => {
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.user) {
      router.replace('/login')
      return
    }
    userEmail.value = session.user.email || ''
    await accountStore.fetchAccounts()
    currentPlan.value = accountStore.effectivePlan || 'free'
  } finally {
    loading.value = false
  }
})

async function submitCheckout() {
  isProcessing.value = true
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.access_token) throw new Error(isEn.value ? 'Please log in again' : 'Silakan login ulang')

    const res = await fetch(`${API_BASE}/api/v1/payment/create-invoice`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${session.access_token}`,
      },
      body: JSON.stringify({
        plan_type: planKey.value,
        payment_method: selectedMethod.value,
        lang: isEn.value ? 'en' : 'id',
      }),
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal membuat invoice')

    router.push(`/invoice/${data.merchantOrderId}`)
  } catch (err: any) {
    showToast(err.message, 'error')
  } finally {
    isProcessing.value = false
  }
}
</script>

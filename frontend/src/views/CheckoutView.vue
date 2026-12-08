<template>
  <div class="max-w-5xl mx-auto p-4 sm:p-6 space-y-6 theme-bg theme-text min-h-screen">
    <!-- Top Header -->
    <div class="flex items-center justify-between gap-4 pb-4 divider">
      <div class="flex items-center gap-3">
        <RouterLink
          to="/pricing"
          class="px-3 py-1.5 rounded-lg border theme-border theme-bg-sec text-xs font-bold hover:opacity-80 transition"
        >
          ← Ubah Paket
        </RouterLink>
        <div>
          <h1 class="text-lg sm:text-xl font-bold tracking-tight">Checkout & Pembayaran</h1>
          <p class="text-xs theme-text-muted">Selesaikan pembayaran untuk mengaktifkan paket secara otomatis</p>
        </div>
      </div>
      <span class="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono px-2.5 py-1 rounded-full border theme-border theme-bg-sec">
        <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
        SSL Encrypted · Duitku
      </span>
    </div>

    <div v-if="loading" class="text-center py-12 text-sm theme-text-muted animate-pulse">
      Memuat detail pesanan...
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <!-- KOLOM KIRI (7 cols): PILIH METODE PEMBAYARAN -->
      <div class="lg:col-span-7 space-y-5">
        <!-- Info Akun -->
        <div class="card p-4 border theme-border space-y-1">
          <div class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">Akun Penerima Paket</div>
          <div class="flex items-center justify-between gap-2">
            <span class="text-sm font-semibold truncate">{{ userEmail || 'Akun Terdaftar' }}</span>
            <span class="text-[11px] px-2 py-0.5 rounded border theme-border theme-bg-sec font-mono">
              Plan saat ini: {{ currentPlan.toUpperCase() }}
            </span>
          </div>
        </div>

        <!-- Group 1: Virtual Account -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-sm font-bold">Transfer Virtual Account</h2>
              <p class="text-[11px] theme-text-muted">Konfirmasi otomatis dalam hitungan detik (24 jam)</p>
            </div>
            <span class="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">
              Instan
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
              :class="selectedMethod === m.code
                ? 'border-black dark:border-white bg-black/5 dark:bg-white/10 shadow-sm'
                : 'theme-border theme-bg-sec hover:opacity-90'"
            >
              <div class="flex items-center gap-3 min-w-0">
                <!-- Logo Bank Asli (Berwarna) -->
                <div class="w-14 h-9 rounded-lg bg-white border border-zinc-200 flex items-center justify-center px-1.5 shrink-0 shadow-xs">
                  <!-- Mandiri -->
                  <svg v-if="m.code === 'M2'" viewBox="0 0 120 36" class="w-full h-5">
                    <path d="M12 10 C22 4, 34 14, 44 8 C36 16, 22 12, 12 10 Z" fill="#FFB81C"/>
                    <path d="M26 7 C36 2, 48 11, 58 6 C50 13, 36 10, 26 7 Z" fill="#003D79"/>
                    <text x="60" y="26" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="16" fill="#003D79">mandiri</text>
                  </svg>
                  <!-- BNI -->
                  <svg v-else-if="m.code === 'I1'" viewBox="0 0 120 36" class="w-full h-5">
                    <rect x="10" y="8" width="16" height="20" rx="3" fill="#F15A23"/>
                    <text x="68" y="25" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="19" fill="#005E6A">BNI</text>
                  </svg>
                  <!-- BRI -->
                  <svg v-else-if="m.code === 'BR'" viewBox="0 0 120 36" class="w-full h-5">
                    <rect x="12" y="7" width="22" height="22" rx="4" fill="#00529C"/>
                    <text x="23" y="22" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="11" fill="#FFFFFF">BRI</text>
                    <text x="72" y="25" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="18" fill="#00529C">BRI</text>
                  </svg>
                  <!-- Permata -->
                  <svg v-else-if="m.code === 'BT'" viewBox="0 0 120 36" class="w-full h-5">
                    <polygon points="18,7 27,18 18,29 9,18" fill="#63A537"/>
                    <polygon points="24,11 31,18 24,25 17,18" fill="#007A33" opacity="0.85"/>
                    <text x="75" y="23" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="14" fill="#007A33">Permata</text>
                  </svg>
                  <!-- CIMB Niaga -->
                  <svg v-else-if="m.code === 'B1'" viewBox="0 0 120 36" class="w-full h-5">
                    <polygon points="10,10 22,10 28,18 22,26 10,26 16,18" fill="#EC1C24"/>
                    <text x="73" y="24" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="16" fill="#790008">CIMB</text>
                  </svg>
                </div>

                <div class="min-w-0">
                  <div class="text-xs font-bold truncate">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5 truncate">{{ m.desc }}</p>
                </div>
              </div>

              <span
                class="w-4 h-4 rounded-full border flex items-center justify-center shrink-0"
                :class="selectedMethod === m.code ? 'border-black dark:border-white' : 'theme-border'"
              >
                <span v-if="selectedMethod === m.code" class="w-2 h-2 rounded-full bg-black dark:bg-white"></span>
              </span>
            </button>
          </div>
        </div>

        <!-- Group 2: Gerai Retail -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3">
          <div>
            <h2 class="text-sm font-bold">Gerai Retail / Tunai</h2>
            <p class="text-[11px] theme-text-muted">Bayar langsung di kasir menggunakan kode pembayaran</p>
          </div>

          <div class="grid grid-cols-1 gap-2.5">
            <button
              v-for="m in retailMethods"
              :key="m.code"
              type="button"
              :disabled="isProcessing"
              @click="selectedMethod = m.code"
              class="p-3 rounded-xl border text-left flex items-center justify-between gap-3 transition-all"
              :class="selectedMethod === m.code
                ? 'border-black dark:border-white bg-black/5 dark:bg-white/10 shadow-sm'
                : 'theme-border theme-bg-sec hover:opacity-90'"
            >
              <div class="flex items-center gap-3 min-w-0">
                <!-- Logo Alfamart / Pegadaian / Pos -->
                <div class="w-20 h-9 rounded-lg bg-white border border-zinc-200 flex items-center justify-center px-1.5 shrink-0 shadow-xs">
                  <svg viewBox="0 0 140 36" class="w-full h-6">
                    <rect x="2" y="5" width="136" height="26" rx="4" fill="#D71920"/>
                    <rect x="2" y="25" width="136" height="3" fill="#005DAA"/>
                    <rect x="2" y="28" width="136" height="3" fill="#FFF200"/>
                    <text x="70" y="21" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="14" fill="#FFFFFF">Alfamart</text>
                  </svg>
                </div>

                <div class="min-w-0">
                  <div class="text-xs font-bold">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5">{{ m.desc }}</p>
                </div>
              </div>

              <span
                class="w-4 h-4 rounded-full border flex items-center justify-center shrink-0"
                :class="selectedMethod === m.code ? 'border-black dark:border-white' : 'theme-border'"
              >
                <span v-if="selectedMethod === m.code" class="w-2 h-2 rounded-full bg-black dark:bg-white"></span>
              </span>
            </button>
          </div>
        </div>

        <!-- Group 3: QRIS & E-Wallet (Coming Soon) -->
        <div class="card p-4 sm:p-5 border theme-border space-y-3 opacity-80">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-sm font-bold">QRIS & E-Wallet</h2>
            </div>
            <span class="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full border theme-border">
              Coming Soon
            </span>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div
              v-for="m in comingSoonMethods"
              :key="m.code"
              class="p-3 rounded-xl border theme-border theme-bg-sec flex items-center justify-between gap-2.5 cursor-not-allowed opacity-70"
            >
              <div class="flex items-center gap-3 min-w-0">
                <div class="w-14 h-9 rounded-lg bg-white border border-zinc-200 flex items-center justify-center px-1.5 shrink-0">
                  <!-- Logo QRIS -->
                  <svg v-if="m.code === 'SP'" viewBox="0 0 120 36" class="w-full h-5">
                    <text x="60" y="24" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="18" fill="#111111">QR<tspan fill="#E31E24">IS</tspan></text>
                  </svg>
                  <!-- Logo E-Wallet (DANA / OVO / ShopeePay) -->
                  <svg v-else viewBox="0 0 120 36" class="w-full h-5">
                    <circle cx="28" cy="18" r="9" fill="#118EEA"/>
                    <circle cx="60" cy="18" r="9" fill="#4C3494"/>
                    <circle cx="92" cy="18" r="9" fill="#EE4D2D"/>
                  </svg>
                </div>
                <div class="min-w-0">
                  <div class="text-xs font-bold truncate">{{ m.name }}</div>
                  <p class="text-[10px] theme-text-muted mt-0.5 truncate">{{ m.desc }}</p>
                </div>
              </div>
              <span class="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded border theme-border shrink-0">
                Soon
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- KOLOM KANAN (5 cols): RINGKASAN CART & TOTAL -->
      <div class="lg:col-span-5 lg:sticky lg:top-6">
        <div class="card p-5 border-2 border-black dark:border-white space-y-4 shadow-lg">
          <div class="flex items-center justify-between pb-3 divider">
            <span class="text-xs font-bold uppercase tracking-wider theme-text-muted">Ringkasan Pesanan</span>
            <span class="text-[11px] font-mono font-bold px-2 py-0.5 rounded bg-black text-white dark:bg-white dark:text-black">
              30 Hari
            </span>
          </div>

          <!-- Detail Paket -->
          <div class="space-y-2">
            <div class="flex items-start justify-between gap-2">
              <div>
                <h3 class="text-base font-bold">Ixiera {{ selectedPlanInfo.label }}</h3>
                <p class="text-xs theme-text-muted">Langganan 1 Bulan (30 Hari)</p>
              </div>
              <span class="text-sm font-bold">Rp {{ selectedPlanInfo.amount.toLocaleString('id-ID') }}</span>
            </div>

            <ul class="pt-2 space-y-1.5 text-xs theme-text-muted">
              <li class="flex items-center gap-2">✓ <span>{{ selectedPlanInfo.tokens }}</span></li>
              <li class="flex items-center gap-2">✓ <span>Maksimal <b>{{ selectedPlanInfo.accounts }} Akun</b> Threads</span></li>
              <li class="flex items-center gap-2">✓ <span>Autopilot, Bulk AI, Smart Inbox & Analytics</span></li>
            </ul>
          </div>

          <!-- Rincian Harga -->
          <div class="pt-3 border-t theme-border space-y-2 text-xs">
            <div class="flex justify-between theme-text-muted">
              <span>Subtotal Paket</span>
              <span>Rp {{ selectedPlanInfo.amount.toLocaleString('id-ID') }}</span>
            </div>
            <div class="flex justify-between theme-text-muted">
              <span>Metode Dipilih</span>
              <span class="font-semibold theme-text">{{ selectedMethodLabel }}</span>
            </div>
            <div class="flex justify-between theme-text-muted">
              <span>Biaya Admin Gateway</span>
              <span class="text-emerald-600 dark:text-emerald-400 font-semibold">Rp 0 (Ditanggung Ixiera)</span>
            </div>
          </div>

          <!-- Total -->
          <div class="pt-3 border-t theme-border flex items-baseline justify-between">
            <span class="text-sm font-bold">Total Pembayaran</span>
            <div class="text-right">
              <div class="text-2xl font-black tracking-tight">Rp {{ selectedPlanInfo.amount.toLocaleString('id-ID') }}</div>
              <div class="text-[10px] theme-text-muted">Harga final · Tanpa biaya tambahan</div>
            </div>
          </div>

          <!-- Tampilan Nomor VA Langsung di UI Ixiera -->
          <div v-if="invoiceResult" class="p-4 rounded-xl border-2 border-black dark:border-white theme-bg-sec space-y-3">
            <div class="flex items-center justify-between text-[11px]">
              <span class="font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400">● Menunggu Pembayaran</span>
              <span class="font-mono theme-text-muted">{{ invoiceResult.methodName }}</span>
            </div>

            <div class="space-y-1">
              <div class="text-[11px] theme-text-muted">Nomor Virtual Account / Kode Bayar</div>
              <div class="flex items-center justify-between gap-2 p-2.5 rounded-lg border theme-border bg-white dark:bg-zinc-900">
                <span class="font-mono text-base sm:text-lg font-black tracking-wider select-all">{{ invoiceResult.vaNumber }}</span>
                <button
                  type="button"
                  @click="copyVaText(invoiceResult.vaNumber)"
                  class="px-2.5 py-1 rounded-md text-xs font-bold bg-black text-white dark:bg-white dark:text-black shrink-0"
                >
                  {{ copiedVa ? 'Tersalin ✓' : 'Salin' }}
                </button>
              </div>
            </div>

            <div class="text-[11px] theme-text-muted space-y-1 pt-1">
              <div>• Transfer tepat sebesar <b>Rp {{ invoiceResult.amount.toLocaleString('id-ID') }}</b>.</div>
              <div>• Detail tagihan juga sudah dikirim ke <b>{{ userEmail }}</b>.</div>
            </div>

            <div class="flex gap-2 pt-1">
              <RouterLink to="/pricing" class="btn btn-primary flex-1 py-2 text-xs font-bold text-center">
                Saya Sudah Bayar
              </RouterLink>
              <a
                v-if="invoiceResult.paymentUrl"
                :href="invoiceResult.paymentUrl"
                target="_blank"
                rel="noopener"
                class="px-3 py-2 rounded-lg border theme-border text-xs font-semibold hover:opacity-80"
              >
                Instruksi ↗
              </a>
            </div>
          </div>

          <button
            v-else
            type="button"
            @click="submitCheckout"
            :disabled="isProcessing || !selectedMethod"
            class="btn btn-primary w-full py-3 text-sm font-bold"
          >
            {{ isProcessing ? 'Menyiapkan Virtual Account...' : `Bayar Sekarang · Rp ${selectedPlanInfo.amount.toLocaleString('id-ID')}` }}
          </button>

          <p class="text-[11px] theme-text-muted text-center leading-relaxed">
            Nomor VA berlaku selama <b>60 menit</b>. Setelah transfer berhasil, kuota token & limit akun langsung aktif otomatis.
          </p>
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

const route = useRoute()
const router = useRouter()
const accountStore = useAccountStore()
const { showToast } = useNotify()

const loading = ref(true)
const isProcessing = ref(false)
const userEmail = ref('')
const currentPlan = ref('free')
const selectedMethod = ref('M2')
const invoiceResult = ref<{ vaNumber: string; merchantOrderId: string; amount: number; paymentUrl: string; methodName: string } | null>(null)
const copiedVa = ref(false)

const PLAN_CATALOG: Record<string, { label: string; amount: number; tokens: string; accounts: number }> = {
  starter: { label: 'Starter', amount: 59000, tokens: '100.000 Tokens AI / bulan', accounts: 2 },
  pro: { label: 'Pro', amount: 99000, tokens: '300.000 Tokens AI / bulan', accounts: 5 },
  business: { label: 'Business', amount: 179000, tokens: '750.000 Tokens AI / bulan', accounts: 20 },
  agency: { label: 'Agency (BYOK)', amount: 249000, tokens: 'Unlimited AI (Pakai API Key sendiri)', accounts: 50 },
}

const planKey = computed(() => {
  const q = String(route.query.plan || 'pro').toLowerCase()
  return PLAN_CATALOG[q] ? q : 'pro'
})

const selectedPlanInfo = computed(() => PLAN_CATALOG[planKey.value])

const vaMethods = [
  { code: 'M2', name: 'Mandiri VA', desc: 'Livin by Mandiri & ATM' },
  { code: 'I1', name: 'BNI VA', desc: 'wondr / BNI Mobile & ATM' },
  { code: 'BR', name: 'BRI VA', desc: 'BRImo & ATM BRI' },
  { code: 'BT', name: 'Permata VA', desc: 'Bisa transfer dari semua bank' },
  { code: 'B1', name: 'CIMB Niaga VA', desc: 'OCTO Mobile & ATM' },
]

const retailMethods = [
  { code: 'FT', name: 'Alfamart / Pegadaian / Pos Indonesia', desc: 'Tunjukkan kode bayar ke kasir gerai terdekat' },
]

const comingSoonMethods = [
  { code: 'SP', name: 'QRIS All Payment', desc: 'Scan via M-Banking & E-Wallet' },
  { code: 'OV', name: 'OVO / DANA / ShopeePay', desc: 'Pembayaran instan dompet digital' },
]

const allMethods = [...vaMethods, ...retailMethods, ...comingSoonMethods]

const selectedMethodLabel = computed(() => {
  const found = allMethods.find((m) => m.code === selectedMethod.value)
  return found ? found.name : selectedMethod.value
})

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
  if (!selectedMethod.value) return
  isProcessing.value = true
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.access_token) {
      throw new Error('Silakan login ulang terlebih dahulu')
    }

    const res = await fetch(`${API_BASE}/api/v1/payment/create-invoice`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${session.access_token}`
      },
      body: JSON.stringify({
        plan_type: planKey.value,
        payment_method: selectedMethod.value,
      })
    })

    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal membuat invoice')
    if (!data.vaNumber && !data.paymentUrl) throw new Error('Data pembayaran tidak tersedia')

    if (data.vaNumber) {
      invoiceResult.value = {
        vaNumber: data.vaNumber,
        merchantOrderId: data.merchantOrderId || '',
        amount: Number(data.amount || selectedPlanInfo.value.amount),
        paymentUrl: data.paymentUrl || '',
        methodName: selectedMethodLabel.value,
      }
      showToast('Nomor Virtual Account berhasil dibuat!', 'success')
    } else {
      window.location.href = data.paymentUrl
    }
  } catch (err: any) {
    showToast('Gagal memulai pembayaran: ' + err.message, 'error')
  } finally {
    isProcessing.value = false
  }
}

async function copyVaText(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    copiedVa.value = true
    showToast('Nomor Virtual Account disalin!', 'success')
    setTimeout(() => { copiedVa.value = false }, 2500)
  } catch {
    showToast('Gagal menyalin otomatis, silakan salin manual', 'error')
  }
}
</script>

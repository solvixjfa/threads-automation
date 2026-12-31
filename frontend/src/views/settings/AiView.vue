<template>
  <div class="space-y-5">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2 class="text-base font-bold">{{ isEn ? 'Billing & Invoices' : 'Paket & Tagihan' }}</h2>
        <p class="text-xs theme-text-muted mt-0.5">
          {{ isEn ? 'Manage your subscription, view payment history, and BYOK keys.' : 'Kelola langganan aktif, riwayat tagihan, dan API key BYOK.' }}
        </p>
      </div>
      <div class="flex items-center gap-2">
        <button @click="load(false)" :disabled="loading" class="text-xs font-bold theme-text-muted hover:theme-text underline">
          Refresh
        </button>
        <Badge :variant="plan !== 'none' && plan !== 'free' ? 'success' : 'danger'">
          {{ planName }}
        </Badge>
      </div>
    </div>

    <!-- SUB-MENU HORIZONTAL (SCROLLABLE TABS) -->
    <div class="flex items-center gap-2 overflow-x-auto pb-1 no-scrollbar border-b theme-border">
      <button
        v-for="tab in subTabs"
        :key="tab.key"
        type="button"
        @click="activeSubTab = tab.key"
        class="px-3.5 py-2 rounded-t-lg text-xs font-bold whitespace-nowrap transition flex items-center gap-1.5 border-b-2 -mb-[1px]"
        :class="activeSubTab === tab.key
          ? 'border-black dark:border-white theme-text bg-black/5 dark:bg-white/10'
          : 'border-transparent theme-text-muted hover:theme-text'"
      >
        <span>{{ isEn ? tab.labelEn : tab.labelId }}</span>
        <span
          v-if="tab.key === 'invoices' && pendingCount > 0"
          class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-500/20 text-amber-600 dark:text-amber-400"
        >
          {{ pendingCount }}
        </span>
      </button>
    </div>

    <div v-if="loading" class="space-y-3">
      <div class="h-12 skeleton"></div>
      <div class="h-24 skeleton"></div>
    </div>

    <template v-else>
      <!-- TAB 1: PAKET & KUOTA -->
      <div v-if="activeSubTab === 'plan'" class="space-y-4">
        <div v-if="pendingPlan" class="p-4 rounded-xl border border-amber-500/30 bg-amber-500/5 text-amber-600 dark:text-amber-400 space-y-2">
          <p class="text-sm font-bold">{{ isEn ? 'Awaiting Confirmation' : 'Menunggu Pembayaran' }}</p>
          <p class="text-xs">
            {{ isEn ? 'You have a pending order for' : 'Kamu memiliki tagihan aktif untuk paket' }}
            <b>{{ getPlanLabel(pendingPlan) }}</b>.
          </p>
        </div>

        <div class="card p-5 border theme-border space-y-4">
          <div class="flex justify-between items-center">
            <span class="text-xs font-bold uppercase tracking-wider theme-text-muted">
              {{ isEn ? 'Current Plan' : 'Paket Aktif' }}
            </span>
            <span v-if="planExpiresAt" class="text-xs font-mono theme-text-muted">
              {{ isEn ? 'Expires:' : 'Berlaku s/d:' }} {{ formatDate(planExpiresAt) }}
            </span>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div class="text-2xl font-black">{{ planName }}</div>
              <div v-if="plan === 'agency' || plan === 'paid_byok'" class="text-sm font-bold text-[var(--success)] mt-1">
                Unlimited (BYOK Active)
              </div>
              <div v-else class="text-sm theme-text-muted mt-1">
                {{ creditBalance.toLocaleString('id-ID') }} {{ isEn ? 'Tokens Remaining' : 'Sisa Token AI' }}
              </div>
            </div>
            <RouterLink to="/pricing" class="btn btn-primary btn-sm">
              {{ isEn ? 'Upgrade / Renew' : 'Upgrade / Perpanjang' }}
            </RouterLink>
          </div>
        </div>
      </div>

      <!-- TAB 2: RIWAYAT TAGIHAN / INVOICE -->
      <div v-else-if="activeSubTab === 'invoices'" class="space-y-3">
        <div v-if="invoices.length === 0" class="card p-6 border theme-border text-center space-y-3">
          <p class="text-xs theme-text-muted">
            {{ isEn ? 'No invoices found yet.' : 'Belum ada riwayat tagihan.' }}
          </p>
          <RouterLink to="/pricing" class="btn btn-primary btn-sm inline-block">
            {{ isEn ? 'View Plans' : 'Lihat Paket' }}
          </RouterLink>
        </div>

        <RouterLink
          v-for="inv in invoices"
          :key="inv.order_id"
          :to="`/invoice/${inv.order_id}`"
          class="card p-4 border theme-border flex items-center justify-between gap-3 hover:border-[var(--border-strong)] transition block"
        >
          <div class="min-w-0 space-y-1">
            <div class="flex items-center gap-2">
              <span class="text-sm font-bold">Ixiera {{ getPlanLabel(inv.plan_type) }}</span>
              <span
                class="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full"
                :class="inv.status === 'paid'
                  ? 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400'
                  : inv.status === 'expired'
                    ? 'bg-red-500/15 text-red-500'
                    : 'bg-amber-500/15 text-amber-600 dark:text-amber-400'"
              >
                {{ inv.status === 'paid'
                  ? (isEn ? 'Paid' : 'Lunas')
                  : inv.status === 'expired'
                    ? (isEn ? 'Expired' : 'Kedaluwarsa')
                    : (isEn ? 'Pending' : 'Menunggu Bayar') }}
              </span>
            </div>
            <div class="text-[11px] font-mono theme-text-muted truncate">{{ inv.order_id }}</div>
            <div class="text-[11px] theme-text-muted">{{ formatDateTime(inv.created_at) }}</div>
          </div>

          <div class="text-right shrink-0">
            <div class="text-sm font-black">Rp {{ Number(inv.amount || 0).toLocaleString('id-ID') }}</div>
            <div class="text-[11px] font-bold underline mt-1">
              {{ inv.status === 'pending' ? (isEn ? 'Pay Now →' : 'Bayar →') : (isEn ? 'Detail →' : 'Detail →') }}
            </div>
          </div>
        </RouterLink>
      </div>

      <!-- TAB 3: API KEYS (BYOK) -->
      <div v-else-if="activeSubTab === 'byok'" class="card p-5 border theme-border space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-sm font-bold">API Keys (BYOK)</h3>
            <p class="text-xs theme-text-muted mt-0.5">
              {{ isEn ? 'Bring Your Own Key for Agency plan users.' : 'Gunakan API Key sendiri khusus pengguna paket Agency.' }}
            </p>
          </div>
          <Badge v-if="plan !== 'agency' && plan !== 'paid_byok'" variant="danger">Locked</Badge>
        </div>

        <div v-if="plan !== 'agency' && plan !== 'paid_byok'" class="p-4 rounded-lg border border-red-500/20 bg-red-500/5 text-red-500 text-xs text-center space-y-2">
          <div>
            {{ isEn
              ? 'This feature is locked. Upgrade to Agency (BYOK) to use your own Gemini & Groq API Keys.'
              : 'Fitur ini terkunci. Upgrade ke Agency (BYOK) untuk menggunakan API Key sendiri.' }}
          </div>
          <RouterLink to="/checkout?plan=agency" class="btn btn-primary btn-sm inline-block">
            {{ isEn ? 'Upgrade to Agency' : 'Upgrade ke Agency' }}
          </RouterLink>
        </div>

        <div v-else class="space-y-4 pt-1">
          <div class="space-y-1">
            <label class="label">Gemini API Key</label>
            <div class="flex gap-2">
              <input v-model="geminiKey" type="password" placeholder="AIzaSy..." class="input flex-1" />
              <Button v-if="!hasGeminiKey" @click="saveKey('gemini')" :disabled="saving">Save</Button>
              <Button v-else variant="danger" @click="removeKey('gemini')">Remove</Button>
            </div>
          </div>
          <div class="space-y-1">
            <label class="label">Groq API Key</label>
            <div class="flex gap-2">
              <input v-model="groqKey" type="password" placeholder="gsk_..." class="input flex-1" />
              <Button v-if="!hasGroqKey" @click="saveKey('groq')" :disabled="saving">Save</Button>
              <Button v-else variant="danger" @click="removeKey('groq')">Remove</Button>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- MODAL SUKSES UPGRADE -->
    <Teleport to="body">
      <div v-if="showSuccessModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
        <div class="card max-w-sm w-full p-6 space-y-4 bg-[var(--bg)] text-center">
          <div class="w-16 h-16 mx-auto bg-green-500/10 text-green-500 rounded-full flex items-center justify-center text-3xl mb-2">✓</div>
          <h3 class="text-xl font-bold">{{ isEn ? 'Upgrade Successful!' : 'Upgrade Berhasil!' }}</h3>
          <p class="text-sm theme-text-muted">
            {{ isEn ? 'Your account is now active on' : 'Selamat! Akun kamu sudah aktif di paket' }} <b>{{ planName }}</b>.
          </p>
          <Button @click="showSuccessModal = false" class="w-full mt-4">{{ isEn ? 'Continue' : 'Mulai Berkarya' }}</Button>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import { Button, Badge } from '../../components/ui'
import { useAccountStore } from '../../stores/accounts'

const { locale } = useI18n()
const isEn = computed(() => String(locale.value || '').toLowerCase().startsWith('en'))

const accountStore = useAccountStore()
const { showToast } = useNotify()

const loading = ref(true)
const saving = ref(false)
const accountId = ref<string | null>(null)
const showSuccessModal = ref(false)
let pollInterval: any = null

const activeSubTab = ref<'plan' | 'invoices' | 'byok'>('plan')
const subTabs: { key: 'plan' | 'invoices' | 'byok'; labelId: string; labelEn: string }[] = [
  { key: 'plan', labelId: 'Paket & Kuota', labelEn: 'Plan & Quota' },
  { key: 'invoices', labelId: 'Riwayat Tagihan', labelEn: 'Invoices' },
  { key: 'byok', labelId: 'API Keys (BYOK)', labelEn: 'API Keys (BYOK)' },
]

const plan = ref('none')
const pendingPlan = ref<string | null>(null)
const planExpiresAt = ref<string | null>(null)
const creditBalance = ref(0)
const invoices = ref<any[]>([])

const geminiKey = ref('')
const groqKey = ref('')
const hasGeminiKey = ref(false)
const hasGroqKey = ref(false)

const planName = computed(() => getPlanLabel(plan.value))
const pendingCount = computed(() => invoices.value.filter((i) => i.status === 'pending').length)

function getPlanLabel(p: string) {
  if (p === 'trial') return 'Trial'
  if (p === 'starter') return 'Starter'
  if (p === 'pro') return 'Pro'
  if (p === 'business') return 'Business'
  if (p === 'agency') return 'Agency (BYOK)'
  if (p === 'paid_credit') return 'Pro Token'
  if (p === 'paid_byok') return 'Pro BYOK'
  return 'Free'
}

function formatDate(iso: string) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString(isEn.value ? 'en-US' : 'id-ID', { dateStyle: 'medium' })
}

function formatDateTime(iso: string) {
  if (!iso) return ''
  return new Date(iso).toLocaleString(isEn.value ? 'en-US' : 'id-ID', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function fetchInvoices() {
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.user) return
    const { data } = await supabase
      .schema('threads')
      .from('payment_invoices')
      .in('status', ['paid', 'pending'])
      .select('*')
      .eq('user_id', session.user.id)
      .order('created_at', { ascending: false })
      .limit(25)
    invoices.value = data || []
  } catch {
    // ignore if table not accessible
  }
}

async function load(isSilent = false) {
  if (!isSilent) loading.value = true
  try {
    await Promise.all([accountStore.fetchAccounts(true), fetchInvoices()])
    const account = accountStore.activeAccount

    if (account) {
      const oldPlan = plan.value
      accountId.value = account.id
      plan.value = account.plan || 'none'
      pendingPlan.value = account.pending_plan
      planExpiresAt.value = account.plan_expires_at
      creditBalance.value = account.credit_balance || 0

      hasGeminiKey.value = !!account.custom_gemini_key
      hasGroqKey.value = !!account.custom_groq_key

      if (!isSilent) {
        geminiKey.value = account.custom_gemini_key ? '********' : ''
        groqKey.value = account.custom_groq_key ? '********' : ''
      }

      const paidPlans = ['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok']
      if (isSilent && oldPlan !== plan.value && paidPlans.includes(plan.value)) {
        showSuccessModal.value = true
        if (pollInterval) clearInterval(pollInterval)
      }
    }
  } catch (err: any) {
    if (!isSilent) showToast('Failed to load: ' + err.message, 'error')
  } finally {
    if (!isSilent) loading.value = false
  }
}

async function saveKey(provider: 'gemini' | 'groq') {
  if (!accountId.value) return
  const keyToSave = provider === 'gemini' ? geminiKey.value.trim() : groqKey.value.trim()
  if (!keyToSave || keyToSave === '********') {
    showToast('Masukkan API Key baru', 'error')
    return
  }

  saving.value = true
  try {
    const url = provider === 'gemini'
      ? `https://generativelanguage.googleapis.com/v1beta/models?key=${keyToSave}`
      : 'https://api.groq.com/openai/v1/models'
    const headers: any = provider === 'groq' ? { Authorization: `Bearer ${keyToSave}` } : {}
    const res = await fetch(url, { headers })
    if (!res.ok) throw new Error('API Key tidak valid atau limit tercapai.')

    const updateData = provider === 'gemini' ? { custom_gemini_key: keyToSave } : { custom_groq_key: keyToSave }
    const { error } = await supabase.schema('threads').from('threads_accounts').update(updateData).eq('id', accountId.value)
    if (error) throw error

    showToast(`${provider.toUpperCase()} Key berhasil disimpan!`, 'success')
    if (provider === 'gemini') { hasGeminiKey.value = true; geminiKey.value = '********' }
    if (provider === 'groq') { hasGroqKey.value = true; groqKey.value = '********' }
    await accountStore.fetchAccounts(true)
  } catch (err: any) {
    showToast('Gagal: ' + err.message, 'error')
  } finally {
    saving.value = false
  }
}

async function removeKey(provider: 'gemini' | 'groq') {
  if (!accountId.value) return
  saving.value = true
  try {
    const updateData = provider === 'gemini' ? { custom_gemini_key: null } : { custom_groq_key: null }
    const { error } = await supabase.schema('threads').from('threads_accounts').update(updateData).eq('id', accountId.value)
    if (error) throw error
    showToast(`${provider.toUpperCase()} Key dihapus.`, 'info')
    if (provider === 'gemini') { hasGeminiKey.value = false; geminiKey.value = '' }
    if (provider === 'groq') { hasGroqKey.value = false; groqKey.value = '' }
    await accountStore.fetchAccounts(true)
  } catch (err: any) {
    showToast('Gagal hapus: ' + err.message, 'error')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  load()
  pollInterval = setInterval(() => {
    if (!['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(plan.value)) {
      load(true)
    }
  }, 60000)
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
})
</script>

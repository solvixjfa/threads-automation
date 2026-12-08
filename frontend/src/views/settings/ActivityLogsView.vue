<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">{{ $t('settings.tabs.logs') }}</h2>
        <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_logs') }}</p>
      </div>
      <button
        type="button"
        @click="loadLogs(page)"
        :disabled="isLoading"
        class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 disabled:opacity-50"
      >
        {{ isLoading ? '...' : $t('common.refresh') }}
      </button>
    </div>

    <!-- Ringkasan Token: Awal, Pengeluaran, Sisa -->
    <div class="grid grid-cols-3 gap-2">
      <div class="card p-3">
        <div class="text-[10px] uppercase tracking-wider theme-text-muted font-semibold">
          {{ $locale === 'id' ? 'Token Awal' : 'Initial Tokens' }}
        </div>
        <div class="text-sm sm:text-base font-bold font-mono mt-1">
          {{ formatNum(tokenSummary.initial_tokens) }}
        </div>
      </div>
      <div class="card p-3">
        <div class="text-[10px] uppercase tracking-wider theme-text-muted font-semibold">
          {{ $locale === 'id' ? 'Total Terpakai' : 'Total Spent' }}
        </div>
        <div class="text-sm sm:text-base font-bold font-mono mt-1">
          -{{ formatNum(tokenSummary.total_spent_tokens) }}
        </div>
      </div>
      <div class="card p-3 border-zinc-950 dark:border-white">
        <div class="text-[10px] uppercase tracking-wider theme-text-muted font-semibold">
          {{ $locale === 'id' ? 'Sisa Token' : 'Remaining' }}
        </div>
        <div class="text-sm sm:text-base font-bold font-mono mt-1">
          {{ formatNum(tokenSummary.remaining_tokens) }}
        </div>
      </div>
    </div>

    <div v-if="logs.length === 0" class="card p-6 text-center text-xs theme-text-muted">
      {{ $locale === 'id' ? 'Belum ada riwayat aktivitas.' : 'No activity logs yet.' }}
    </div>

    <div v-else class="space-y-2.5">
      <div v-for="log in logs" :key="log.id || log.created_at" class="card p-3.5 space-y-1">
        <div class="flex items-center justify-between gap-2 text-[11px] font-mono theme-text-muted">
          <span>{{ log.action_type || 'AGENT' }}</span>
          <span>{{ formatTime(log.created_at) }}</span>
        </div>
        <div class="text-xs font-medium">{{ log.summary }}</div>
        <div class="flex items-center justify-between text-[11px] theme-text-muted pt-0.5">
          <span>{{ log.tokens_used ? `-${formatNum(log.tokens_used)} tokens` : '' }}</span>
          <span>{{ log.telegram_sent ? ($locale === 'id' ? 'Telegram: Terkirim' : 'Telegram: Sent') : '' }}</span>
        </div>
      </div>

      <!-- Kontrol Multipage (Max 5 per halaman) -->
      <div class="flex items-center justify-between pt-1">
        <button
          type="button"
          @click="goPage(page - 1)"
          :disabled="page <= 1 || isLoading"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold disabled:opacity-40 hover:bg-zinc-500/10"
        >
          ← {{ $locale === 'id' ? 'Sebelumnya' : 'Prev' }}
        </button>
        <span class="text-[11px] font-mono theme-text-muted">
          {{ $locale === 'id' ? `Hal ${page} / ${totalPages} (Max 5/hal)` : `Page ${page} / ${totalPages}` }}
        </span>
        <button
          type="button"
          @click="goPage(page + 1)"
          :disabled="page >= totalPages || isLoading"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold disabled:opacity-40 hover:bg-zinc-500/10"
        >
          {{ $locale === 'id' ? 'Berikutnya' : 'Next' }} →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAccountStore } from '../../stores/accounts'

const { locale } = useI18n()
const $locale = computed(() => locale.value)
const accountStore = useAccountStore()
const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'
const CACHE_PREFIX = 'ixiera_activity_logs_v1_'

const logs = ref<any[]>([])
const page = ref(1)
const totalPages = ref(1)
const isLoading = ref(false)
const tokenSummary = reactive({
  initial_tokens: 0,
  total_spent_tokens: 0,
  remaining_tokens: 0,
})

function formatNum(n?: number) {
  return Number(n || 0).toLocaleString('id-ID')
}

function formatTime(iso?: string) {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleString(locale.value === 'id' ? 'id-ID' : 'en-US', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return iso
  }
}

function applyPayload(data: any) {
  const list = Array.isArray(data.logs) ? data.logs : (Array.isArray(data) ? data : [])
  logs.value = list.slice(0, 5)
  if (typeof data.page === 'number') page.value = data.page
  if (typeof data.total_pages === 'number') totalPages.value = Math.max(1, data.total_pages)
  if (data.token_summary) {
    tokenSummary.initial_tokens = Number(data.token_summary.initial_tokens || 0)
    tokenSummary.total_spent_tokens = Number(data.token_summary.total_spent_tokens || 0)
    tokenSummary.remaining_tokens = Number(data.token_summary.remaining_tokens || 0)
  }
}

async function loadLogs(targetPage = 1) {
  const accId = accountStore.activeAccountId
  if (!accId) return
  const cacheKey = `${CACHE_PREFIX}${accId}_p${targetPage}`
  try {
    const cachedRaw = localStorage.getItem(cacheKey)
    if (cachedRaw) {
      applyPayload(JSON.parse(cachedRaw))
    }
  } catch {}

  isLoading.value = true
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}?page=${targetPage}&limit=5`)
    if (!res.ok) return
    const data = await res.json()
    applyPayload(data)
    try {
      localStorage.setItem(cacheKey, JSON.stringify(data))
    } catch {}
  } catch {
    // ignore
  } finally {
    isLoading.value = false
  }
}

function goPage(nextPage: number) {
  if (nextPage < 1 || nextPage > totalPages.value) return
  page.value = nextPage
  loadLogs(nextPage)
}

onMounted(() => loadLogs(1))
watch(() => accountStore.activeAccountId, () => {
  page.value = 1
  loadLogs(1)
})
</script>

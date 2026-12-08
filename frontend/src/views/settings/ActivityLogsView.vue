<template>
  <div class="space-y-4 pb-24">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">{{ $t('settings.tabs.logs') }}</h2>
        <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_logs') }}</p>
      </div>
      <div class="flex items-center gap-1.5">
        <button
          v-if="logs.length > 0"
          type="button"
          @click="clearAllLogs"
          :disabled="isClearing || isLoading"
          class="px-3 py-1.5 rounded-lg border border-red-500/40 text-red-500 text-xs font-semibold hover:bg-red-500/10 disabled:opacity-40"
        >
          {{ isClearing ? '...' : ($locale === 'id' ? 'Hapus Semua' : 'Clear All') }}
        </button>
        <button
          type="button"
          @click="refreshLogs"
          :disabled="isLoading"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 disabled:opacity-50"
        >
          {{ isLoading ? '...' : $t('common.refresh') }}
        </button>
      </div>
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
      <div v-for="log in logs" :key="log.id || log.created_at" class="card p-3.5 space-y-1.5">
        <div class="flex items-center justify-between gap-2 text-[11px] font-mono theme-text-muted">
          <span>{{ log.action_type || 'AGENT' }}</span>
          <div class="flex items-center gap-2">
            <span>{{ formatTime(log.created_at) }}</span>
            <button
              v-if="log.id"
              type="button"
              @click="deleteSingleLog(log.id)"
              :disabled="deletingId === log.id"
              class="text-[10px] font-sans font-semibold text-red-500 hover:underline disabled:opacity-40"
            >
              {{ deletingId === log.id ? '...' : ($locale === 'id' ? 'Hapus' : 'Delete') }}
            </button>
          </div>
        </div>
        <div class="text-xs font-medium">{{ log.summary }}</div>
        <div class="flex items-center justify-between text-[11px] theme-text-muted pt-0.5">
          <span>{{ log.tokens_used ? `-${formatNum(log.tokens_used)} tokens` : '' }}</span>
          <span>{{ log.telegram_sent ? ($locale === 'id' ? 'Telegram: Terkirim' : 'Telegram: Sent') : '' }}</span>
        </div>
      </div>

      <!-- Load More terpusat & aman dari floating AI Agent -->
      <div v-if="hasMore" class="pt-1 flex justify-center">
        <button
          type="button"
          @click="loadMore"
          :disabled="isLoadingMore"
          class="w-full sm:w-auto px-5 py-2 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 disabled:opacity-40"
        >
          {{
            isLoadingMore
              ? ($locale === 'id' ? 'Memuat...' : 'Loading...')
              : ($locale === 'id' ? `Muat Lebih Banyak (${logs.length}/${totalLogs})` : `Load More (${logs.length}/${totalLogs})`)
          }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAccountStore } from '../../stores/accounts'
import { useNotify } from '../../composables/useNotify'

const { locale } = useI18n()
const $locale = computed(() => locale.value)
const accountStore = useAccountStore()
const { showToast } = useNotify()
const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'
const CACHE_PREFIX = 'ixiera_activity_logs_v2_'

const logs = ref<any[]>([])
const page = ref(1)
const totalLogs = ref(0)
const isLoading = ref(false)
const isLoadingMore = ref(false)
const isClearing = ref(false)
const deletingId = ref<string | null>(null)
const tokenSummary = reactive({
  initial_tokens: 0,
  total_spent_tokens: 0,
  remaining_tokens: 0,
})

const hasMore = computed(() => logs.value.length < totalLogs.value)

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

function applyFirstPage(data: any) {
  const list = Array.isArray(data.logs) ? data.logs : (Array.isArray(data) ? data : [])
  logs.value = list
  page.value = 1
  totalLogs.value = typeof data.total === 'number' ? data.total : list.length
  if (data.token_summary) {
    tokenSummary.initial_tokens = Number(data.token_summary.initial_tokens || 0)
    tokenSummary.total_spent_tokens = Number(data.token_summary.total_spent_tokens || 0)
    tokenSummary.remaining_tokens = Number(data.token_summary.remaining_tokens || 0)
  }
}

async function refreshLogs() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  const cacheKey = `${CACHE_PREFIX}${accId}`
  try {
    const cachedRaw = localStorage.getItem(cacheKey)
    if (cachedRaw) {
      applyFirstPage(JSON.parse(cachedRaw))
    }
  } catch {}

  isLoading.value = true
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}?page=1&limit=5`)
    if (!res.ok) return
    const data = await res.json()
    applyFirstPage(data)
    try {
      localStorage.setItem(cacheKey, JSON.stringify(data))
    } catch {}
  } catch {
    // ignore
  } finally {
    isLoading.value = false
  }
}

async function loadMore() {
  const accId = accountStore.activeAccountId
  if (!accId || isLoadingMore.value || !hasMore.value) return
  isLoadingMore.value = true
  const nextPage = page.value + 1
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}?page=${nextPage}&limit=5`)
    if (!res.ok) return
    const data = await res.json()
    const incoming = Array.isArray(data.logs) ? data.logs : []
    const existingIds = new Set(logs.value.map((x) => x.id))
    const merged = [...logs.value, ...incoming.filter((x: any) => !existingIds.has(x.id))]
    logs.value = merged
    page.value = nextPage
    if (typeof data.total === 'number') totalLogs.value = data.total
  } catch {
    // ignore
  } finally {
    isLoadingMore.value = false
  }
}

async function deleteSingleLog(logId: string) {
  const accId = accountStore.activeAccountId
  if (!accId || !logId) return
  deletingId.value = logId
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}/${logId}`, {
      method: 'DELETE',
    })
    if (res.ok) {
      logs.value = logs.value.filter((item) => item.id !== logId)
      totalLogs.value = Math.max(0, totalLogs.value - 1)
      try {
        localStorage.removeItem(`${CACHE_PREFIX}${accId}`)
      } catch {}
      showToast($locale.value === 'id' ? 'Riwayat dihapus.' : 'Log deleted.', 'success')
    }
  } catch {
    showToast($locale.value === 'id' ? 'Gagal menghapus riwayat.' : 'Failed to delete log.', 'error')
  } finally {
    deletingId.value = null
  }
}

async function clearAllLogs() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  const okConfirm = window.confirm(
    $locale.value === 'id'
      ? 'Hapus semua riwayat aktivitas untuk akun ini?'
      : 'Clear all activity logs for this account?'
  )
  if (!okConfirm) return

  isClearing.value = true
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}`, {
      method: 'DELETE',
    })
    if (res.ok) {
      logs.value = []
      totalLogs.value = 0
      page.value = 1
      try {
        localStorage.removeItem(`${CACHE_PREFIX}${accId}`)
      } catch {}
      showToast($locale.value === 'id' ? 'Semua riwayat berhasil dihapus.' : 'All logs cleared.', 'success')
    }
  } catch {
    showToast($locale.value === 'id' ? 'Gagal menghapus semua riwayat.' : 'Failed to clear logs.', 'error')
  } finally {
    isClearing.value = false
  }
}

onMounted(refreshLogs)
watch(() => accountStore.activeAccountId, refreshLogs)
</script>

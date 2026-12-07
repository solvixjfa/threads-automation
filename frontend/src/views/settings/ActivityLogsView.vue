<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">{{ $t('settings.tabs.logs') }}</h2>
        <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_logs') }}</p>
      </div>
      <button
        type="button"
        @click="loadLogs"
        class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10"
      >
        {{ $t('common.refresh') }}
      </button>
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
          <span>{{ log.tokens_used ? `-${log.tokens_used} tokens` : '' }}</span>
          <span>{{ log.telegram_sent ? ($locale === 'id' ? 'Telegram: Terkirim' : 'Telegram: Sent') : '' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAccountStore } from '../../stores/accounts'

const { locale } = useI18n()
const $locale = computed(() => locale.value)
const accountStore = useAccountStore()
const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'

const logs = ref<any[]>([])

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

async function loadLogs() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${API_ROOT}/api/v1/agent/logs/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    logs.value = Array.isArray(data.logs) ? data.logs : (Array.isArray(data) ? data : [])
  } catch {
    // ignore
  }
}

onMounted(loadLogs)
watch(() => accountStore.activeAccountId, loadLogs)
</script>

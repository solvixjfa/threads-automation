<template>
  <div class="space-y-5">
    <div>
      <h2 class="text-lg font-bold">{{ $t('settings.tabs.integrations') }}</h2>
      <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_integrations') }}</p>
    </div>

    <div class="card p-4 space-y-3">
      <div class="flex items-center justify-between gap-2">
        <div>
          <div class="text-sm font-bold">Telegram Bot</div>
          <div class="text-xs theme-text-muted">
            {{ statusLabel }}
          </div>
        </div>
        <span
          class="px-2.5 py-1 rounded text-[11px] font-semibold border theme-border"
          :class="connected ? 'bg-zinc-900 text-white dark:bg-white dark:text-black' : 'theme-text-muted'"
        >
          {{ connected ? ($locale === 'id' ? 'Terhubung' : 'Connected') : ($locale === 'id' ? 'Belum Terhubung' : 'Disconnected') }}
        </span>
      </div>

      <div class="flex flex-wrap gap-2 pt-1">
        <button
          type="button"
          @click="sendDailyNow"
          :disabled="!connected || sendingReport"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 disabled:opacity-40"
        >
          {{ sendingReport ? $t('common.processing') : ($locale === 'id' ? 'Kirim Laporan Harian Sekarang' : 'Send Daily Report Now') }}
        </button>
        <button
          type="button"
          @click="loadNotifications"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10"
        >
          {{ $t('common.refresh') }}
        </button>
      </div>
    </div>

    <div class="card p-4 space-y-3">
      <div class="text-sm font-bold">
        {{ $locale === 'id' ? 'Aturan Notifikasi Telegram' : 'Telegram Notification Rules' }}
      </div>

      <div
        v-for="rule in rules"
        :key="rule.event_key"
        class="flex items-center justify-between gap-3 py-2.5 border-b last:border-b-0 theme-border"
      >
        <div class="min-w-0">
          <div class="text-xs font-semibold">{{ ruleTitle(rule.event_key) }}</div>
          <div class="text-[11px] theme-text-muted">{{ ruleDesc(rule.event_key) }}</div>
        </div>

        <div class="flex items-center gap-2 shrink-0">
          <select
            v-model="rule.frequency"
            class="px-2 py-1 rounded border theme-border theme-bg text-[11px]"
          >
            <option value="realtime">{{ $locale === 'id' ? 'Langsung' : 'Realtime' }}</option>
            <option value="hourly">{{ $locale === 'id' ? 'Tiap Jam' : 'Hourly' }}</option>
            <option value="daily_0800">{{ $locale === 'id' ? 'Harian 08:00' : 'Daily 08:00' }}</option>
            <option value="daily_2000">{{ $locale === 'id' ? 'Harian 20:00' : 'Daily 20:00' }}</option>
          </select>

          <input
            type="checkbox"
            v-model="rule.is_enabled"
            class="w-4 h-4 accent-black dark:accent-white cursor-pointer"
          />
        </div>
      </div>

      <div v-if="bannerMsg" class="text-xs font-medium pt-1">
        {{ bannerMsg }}
      </div>

      <button
        type="button"
        @click="saveRules"
        :disabled="saving"
        class="w-full py-2.5 px-4 rounded-lg bg-zinc-900 text-white dark:bg-white dark:text-black text-xs font-bold hover:opacity-90 disabled:opacity-40"
      >
        {{ saving ? $t('common.processing') : $t('common.save') }}
      </button>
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
const API_BASE = `${import.meta.env.VITE_API_URL || 'https://api.ixiera.online'}/api/v1/assistant`

const connected = ref(false)
const chatId = ref('')
const rules = ref<any[]>([])
const saving = ref(false)
const sendingReport = ref(false)
const bannerMsg = ref('')

const statusLabel = computed(() => {
  if (!connected.value) {
    return locale.value === 'id'
      ? 'Hubungkan Telegram di menu Otomasi & Bot atau Asisten Chat'
      : 'Connect Telegram via Automation & Bot or AI Assistant'
  }
  return locale.value === 'id'
    ? `Terhubung ke Chat ID: ${chatId.value}`
    : `Connected to Chat ID: ${chatId.value}`
})

function ruleTitle(key: string) {
  const idMap: Record<string, string> = {
    daily_dashboard_report: 'Laporan Harian Dashboard',
    unreplied_comments: 'Komentar Belum Dibalas',
    autopilot_summary: 'Ringkasan Autopilot',
    post_publish_status: 'Status Publikasi Post',
    low_token_alert: 'Peringatan Saldo Token Menipis',
  }
  const enMap: Record<string, string> = {
    daily_dashboard_report: 'Daily Dashboard Report',
    unreplied_comments: 'Unreplied Comments',
    autopilot_summary: 'Autopilot Summary',
    post_publish_status: 'Post Publish Status',
    low_token_alert: 'Low Token Alert',
  }
  return (locale.value === 'id' ? idMap : enMap)[key] || key
}

function ruleDesc(key: string) {
  const idMap: Record<string, string> = {
    daily_dashboard_report: 'Ringkasan post terbit, antrean, komentar belum dibalas, dan sisa token',
    unreplied_comments: 'Pemberitahuan saat ada komentar masuk yang belum dibalas',
    autopilot_summary: 'Laporan otomatis setiap batch post autopilot selesai dibuat',
    post_publish_status: 'Notifikasi status penerbitan post terjadwal',
    low_token_alert: 'Peringatan ketika saldo token berada di bawah ambang batas',
  }
  const enMap: Record<string, string> = {
    daily_dashboard_report: 'Summary of published posts, queue, unreplied comments, and tokens',
    unreplied_comments: 'Alert when new comments remain unreplied',
    autopilot_summary: 'Summary report whenever autopilot creates a batch',
    post_publish_status: 'Notification on scheduled post publishing status',
    low_token_alert: 'Alert when token balance drops below threshold',
  }
  return (locale.value === 'id' ? idMap : enMap)[key] || ''
}

async function loadNotifications() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${API_BASE}/notifications/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    connected.value = Boolean(data.connected)
    chatId.value = data.chat_id || ''
    rules.value = Array.isArray(data.rules) ? data.rules : []
  } catch {
    // ignore
  }
}

async function saveRules() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  saving.value = true
  bannerMsg.value = ''
  try {
    const res = await fetch(`${API_BASE}/notifications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ account_id: accId, rules: rules.value }),
    })
    const data = await res.json()
    if (!res.ok) {
      bannerMsg.value = data.detail || (locale.value === 'id' ? 'Gagal menyimpan aturan.' : 'Failed to save rules.')
      return
    }
    rules.value = data.rules || rules.value
    bannerMsg.value = locale.value === 'id' ? 'Aturan notifikasi tersimpan.' : 'Notification rules saved.'
  } finally {
    saving.value = false
  }
}

async function sendDailyNow() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  sendingReport.value = true
  bannerMsg.value = ''
  try {
    const res = await fetch(`${API_BASE}/notifications/send-report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ account_id: accId, event_key: 'daily_dashboard_report' }),
    })
    const data = await res.json()
    bannerMsg.value = data.sent
      ? (locale.value === 'id' ? 'Laporan harian terkirim ke Telegram.' : 'Daily report sent to Telegram.')
      : (data.reason || (locale.value === 'id' ? 'Gagal mengirim laporan.' : 'Failed to send report.'))
  } finally {
    sendingReport.value = false
  }
}

onMounted(loadNotifications)
watch(() => accountStore.activeAccountId, loadNotifications)
</script>

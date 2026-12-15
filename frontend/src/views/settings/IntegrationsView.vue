<template>
  <div class="space-y-5">
    <div>
      <h2 class="text-lg font-bold">{{ $t('settings.tabs.integrations') }}</h2>
      <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_integrations') }}</p>
    </div>

    <div v-if="igFeedback" class="card p-3 text-xs font-medium flex items-center justify-between gap-2">
      <span>{{ igFeedback }}</span>
      <button type="button" @click="igFeedback = ''" class="text-[11px] underline theme-text-muted">
        {{ $locale === 'id' ? 'Tutup' : 'Dismiss' }}
      </button>
    </div>

    <!-- Daftar Konektor -->
    <div class="space-y-2.5">
      <!-- Konektor Aktif: Instagram Business / Creator -->
      <div class="card p-4 space-y-3">
        <div class="flex items-center justify-between gap-3">
          <div class="flex items-center gap-3 min-w-0">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center border theme-border theme-bg-sec shrink-0">
              <Instagram class="w-5 h-5" />
            </div>
            <div class="min-w-0">
              <div class="text-sm font-bold flex items-center gap-2">
                <span>Instagram</span>
                <span class="px-1.5 py-0.5 rounded text-[10px] font-semibold border theme-border theme-text-muted">
                  Business / Creator
                </span>
              </div>
              <div class="text-xs theme-text-muted truncate">
                {{
                  igAccounts.length > 0
                    ? ($locale === 'id' ? `${igAccounts.length} akun terhubung · Carousel, Reels & Auto-DM` : `${igAccounts.length} connected · Carousel, Reels & Auto-DM`)
                    : ($locale === 'id' ? 'Publikasi Carousel, Reels, dan auto-reply komentar/DM' : 'Publish Carousels, Reels, and auto-reply comments/DM')
                }}
              </div>
            </div>
          </div>

          <button
            type="button"
            @click="connectInstagram"
            :disabled="connectingIg"
            class="px-3 py-1.5 rounded-lg bg-zinc-900 text-white dark:bg-white dark:text-black text-xs font-bold hover:opacity-90 disabled:opacity-40 shrink-0"
          >
            {{
              connectingIg
                ? $t('common.processing')
                : igAccounts.length > 0
                  ? ($locale === 'id' ? '+ Tambah Akun' : '+ Add Account')
                  : ($locale === 'id' ? 'Hubungkan' : 'Connect')
            }}
          </button>
        </div>

        <!-- Daftar Akun IG yang Terhubung -->
        <div v-if="igAccounts.length > 0" class="pt-2 border-t theme-border space-y-2">
          <div
            v-for="ig in igAccounts"
            :key="ig.id"
            class="flex items-center justify-between gap-3 py-1.5 px-2.5 rounded-lg theme-bg-sec border theme-border"
          >
            <div class="flex items-center gap-2.5 min-w-0">
              <img
                v-if="ig.profile_picture_url"
                :src="ig.profile_picture_url"
                :alt="ig.username || 'Instagram'"
                class="w-7 h-7 rounded-full object-cover border theme-border shrink-0"
              />
              <div
                v-else
                class="w-7 h-7 rounded-full flex items-center justify-center border theme-border text-[11px] font-bold shrink-0"
              >
                {{ (ig.username || 'IG').slice(0, 2).toUpperCase() }}
              </div>
              <div class="min-w-0">
                <div class="text-xs font-bold truncate">@{{ ig.username }}</div>
                <div class="text-[10px] theme-text-muted truncate">
                  {{ ig.connection_status === 'connected' ? ($locale === 'id' ? 'Aktif · Siap Publish' : 'Active · Ready') : ig.connection_status }}
                </div>
              </div>
            </div>

            <button
              type="button"
              @click="handleDisconnectIg(ig.id, ig.username)"
              :disabled="disconnectingId === ig.id"
              class="px-2.5 py-1 rounded border theme-border text-[11px] font-semibold theme-text-muted hover:text-red-500 disabled:opacity-40 shrink-0"
            >
              {{ disconnectingId === ig.id ? '...' : ($locale === 'id' ? 'Putuskan' : 'Disconnect') }}
            </button>
          </div>
        </div>
      </div>

      <!-- Konektor Aktif: Telegram -->
      <div class="card p-4 space-y-3">
        <div class="flex items-center justify-between gap-3">
          <div class="flex items-center gap-3 min-w-0">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center border theme-border theme-bg-sec shrink-0">
              <svg class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 0 0-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z" />
              </svg>
            </div>
            <div class="min-w-0">
              <div class="text-sm font-bold flex items-center gap-2">
                <span>Telegram</span>
              </div>
              <div class="text-xs theme-text-muted truncate">{{ statusLabel }}</div>
            </div>
          </div>

          <span
            class="px-2.5 py-1 rounded text-[11px] font-semibold border theme-border shrink-0"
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

      <!-- Konektor Coming Soon: TikTok, LinkedIn, YouTube Shorts, WhatsApp, Webhook -->
      <div
        v-for="item in upcomingConnectors"
        :key="item.id"
        class="card p-4 flex items-center justify-between gap-3 opacity-75"
      >
        <div class="flex items-center gap-3 min-w-0">
          <div class="w-10 h-10 rounded-xl flex items-center justify-center border theme-border theme-bg-sec shrink-0">
            <component :is="item.icon" class="w-5 h-5 theme-text-muted" />
          </div>
          <div class="min-w-0">
            <div class="text-sm font-bold">{{ item.name }}</div>
            <div class="text-xs theme-text-muted truncate">{{ item.desc }}</div>
          </div>
        </div>
        <span class="px-2.5 py-1 rounded text-[11px] font-semibold border theme-border theme-text-muted shrink-0">
          {{ $locale === 'id' ? 'Segera Hadir' : 'Coming Soon' }}
        </span>
      </div>
    </div>

    <!-- Aturan Notifikasi -->
    <div class="card p-4 space-y-3">
      <div class="text-sm font-bold">
        {{ $locale === 'id' ? 'Aturan Notifikasi' : 'Notification Rules' }}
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
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Instagram, MessageSquare, Webhook, Video, Briefcase, Youtube } from 'lucide-vue-next'
import { useAccountStore } from '../../stores/accounts'
import { useSocialAccountStore } from '../../stores/socialAccounts'

const { locale } = useI18n()
const $locale = computed(() => locale.value)
const route = useRoute()
const router = useRouter()
const accountStore = useAccountStore()
const socialStore = useSocialAccountStore()
const API_BASE = `${import.meta.env.VITE_API_URL || 'https://api.ixiera.online'}/api/v1/assistant`

const DEFAULT_RULES = [
  { event_key: 'daily_dashboard_report', is_enabled: false, frequency: 'daily_0800', config_json: {} },
  { event_key: 'unreplied_comments', is_enabled: false, frequency: 'hourly', config_json: { min_unreplied: 1 } },
  { event_key: 'autopilot_summary', is_enabled: true, frequency: 'realtime', config_json: {} },
  { event_key: 'post_publish_status', is_enabled: false, frequency: 'realtime', config_json: { notify_failed_only: true } },
  { event_key: 'low_token_alert', is_enabled: false, frequency: 'realtime', config_json: { threshold: 5000 } },
]

const connected = ref(false)
const chatId = ref('')
const rules = ref<any[]>(DEFAULT_RULES.map((r) => ({ ...r })))
const saving = ref(false)
const sendingReport = ref(false)
const bannerMsg = ref('')

const connectingIg = ref(false)
const disconnectingId = ref('')
const igFeedback = ref('')

const igAccounts = computed(() => socialStore.instagramAccounts)

const upcomingConnectors = computed(() => [
  {
    id: 'tiktok',
    name: 'TikTok',
    icon: Video,
    desc: locale.value === 'id' ? 'Direct post video Reels & Photo Carousel' : 'Direct video Reels & Photo Carousel publishing',
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    icon: Briefcase,
    desc: locale.value === 'id' ? 'Auto-publish post & PDF Carousel ke profil/halaman' : 'Auto-publish posts & PDF Carousels to profile/page',
  },
  {
    id: 'youtube',
    name: 'YouTube Shorts',
    icon: Youtube,
    desc: locale.value === 'id' ? 'Upload otomatis video vertikal 9:16 dari Visual Studio' : 'Auto-upload 9:16 vertical videos from Visual Studio',
  },
  {
    id: 'whatsapp',
    name: 'WhatsApp',
    icon: MessageSquare,
    desc: locale.value === 'id' ? 'Notifikasi & alur pesan WhatsApp' : 'WhatsApp alerts & message workflows',
  },
  {
    id: 'webhook',
    name: 'Webhook / API',
    icon: Webhook,
    desc: locale.value === 'id' ? 'Kirim event sistem ke endpoint eksternal' : 'Dispatch system events to external endpoints',
  },
])

const statusLabel = computed(() => {
  if (!connected.value) {
    return locale.value === 'id'
      ? 'Hubungkan lewat Asisten Chat atau konfigurasi bot akun'
      : 'Connect via AI Assistant or account bot settings'
  }
  return chatId.value
    ? (locale.value === 'id' ? `Terhubung · Chat ID: ${chatId.value}` : `Connected · Chat ID: ${chatId.value}`)
    : (locale.value === 'id' ? 'Terhubung' : 'Connected')
})

async function connectInstagram() {
  connectingIg.value = true
  igFeedback.value = ''
  try {
    await socialStore.startInstagramOAuth('/settings/integrations')
  } catch (err: any) {
    igFeedback.value = err?.message || (locale.value === 'id' ? 'Gagal menghubungkan Instagram.' : 'Failed to connect Instagram.')
    connectingIg.value = false
  }
}

async function handleDisconnectIg(id: string, username: string | null) {
  disconnectingId.value = id
  igFeedback.value = ''
  try {
    await socialStore.disconnectAccount(id)
    igFeedback.value = locale.value === 'id'
      ? `Akun @${username || 'Instagram'} berhasil diputuskan.`
      : `Disconnected @${username || 'Instagram'}.`
  } catch (err: any) {
    igFeedback.value = err?.message || 'Gagal memutuskan akun.'
  } finally {
    disconnectingId.value = ''
  }
}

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

function mergeRules(apiRules: any[]) {
  const map = new Map<string, any>()
  for (const r of apiRules || []) {
    if (r?.event_key) map.set(r.event_key, r)
  }
  rules.value = DEFAULT_RULES.map((def) => {
    const found = map.get(def.event_key)
    return found
      ? {
          ...def,
          is_enabled: Boolean(found.is_enabled),
          frequency: found.frequency || def.frequency,
          config_json: found.config_json || def.config_json,
        }
      : { ...def }
  })
}

async function loadNotifications() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${API_BASE}/notifications/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    connected.value = Boolean(data.connected || data.telegram_enabled || data.chat_id)
    chatId.value = data.chat_id || ''
    if (Array.isArray(data.rules) && data.rules.length > 0) {
      mergeRules(data.rules)
    }
  } catch {
    // tetap pakai DEFAULT_RULES agar sakelar tidak hilang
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
    if (Array.isArray(data.rules) && data.rules.length > 0) {
      mergeRules(data.rules)
    }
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
      ? (locale.value === 'id' ? 'Laporan harian terkirim.' : 'Daily report sent.')
      : (data.reason || (locale.value === 'id' ? 'Gagal mengirim laporan.' : 'Failed to send report.'))
  } finally {
    sendingReport.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadNotifications(), socialStore.fetchSocialAccounts(true)])

  const igConnected = route.query.ig_connected
  const igUsername = route.query.ig_username
  const igError = route.query.ig_error

  if (igConnected === 'true') {
    igFeedback.value = locale.value === 'id'
      ? `Akun Instagram @${igUsername || ''} berhasil terhubung.`
      : `Instagram account @${igUsername || ''} connected.`
    router.replace({ query: {} })
  } else if (typeof igError === 'string' && igError) {
    igFeedback.value = decodeURIComponent(igError)
    router.replace({ query: {} })
  }
})

watch(() => accountStore.activeAccountId, loadNotifications)
</script>

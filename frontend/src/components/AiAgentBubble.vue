<template>
  <div v-if="accountStore.activeAccount">
    <!-- FLOATING BUBBLE TRIGGER -->
    <button
      @click="openDrawer"
      class="fixed bottom-20 right-4 md:bottom-6 md:right-6 z-40 flex items-center gap-2.5 px-4 py-3 rounded-full border theme-border bg-black text-white dark:bg-white dark:text-black shadow-lg hover:scale-[1.02] active:scale-[0.98] transition"
      title="Ixiera AI Agent & Bulk Generator"
    >
      <span
        class="w-2.5 h-2.5 rounded-full"
        :class="configForm.is_active ? 'bg-emerald-400 animate-pulse' : 'bg-zinc-400'"
      ></span>
      <span class="text-xs font-bold tracking-wide">AI Agent</span>
      <span
        v-if="runningJob"
        class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-white/20 dark:bg-black/15"
      >
        {{ runningJob.total_generated }}/{{ runningJob.total_requested }}
      </span>
    </button>

    <!-- BACKDROP -->
    <div
      v-if="isOpen"
      @click="isOpen = false"
      class="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs transition-opacity"
    ></div>

    <!-- SLIDE-OVER DRAWER -->
    <div
      v-if="isOpen"
      class="fixed inset-y-0 right-0 z-50 w-full max-w-md theme-bg theme-text border-l theme-border shadow-2xl flex flex-col"
    >
      <!-- HEADER -->
      <div class="px-5 py-4 border-b theme-border flex items-center justify-between theme-bg-sec">
        <div>
          <div class="flex items-center gap-2">
            <h2 class="text-sm font-extrabold tracking-tight">Ixiera AI Agent</h2>
            <span
              class="text-[10px] font-bold px-2 py-0.5 rounded-full border theme-border"
              :class="configForm.is_active ? 'bg-black text-white dark:bg-white dark:text-black' : 'theme-text-muted'"
            >
              {{ configForm.is_active ? 'AUTOPILOT ON' : 'MANUAL' }}
            </span>
          </div>
          <p class="text-[11px] theme-text-muted mt-0.5">
            @{{ accountStore.activeAccount.username || 'account' }} · <b>{{ formatTokens(tokenBalance) }} Tokens</b>
          </p>
        </div>
        <button
          @click="isOpen = false"
          class="w-8 h-8 rounded-lg border theme-border flex items-center justify-center text-xs font-bold hover:opacity-75"
        >
          ✕
        </button>
      </div>

      <!-- TABS -->
      <div class="grid grid-cols-3 border-b theme-border text-xs font-bold">
        <button
          v-for="t in tabs"
          :key="t.id"
          @click="activeTab = t.id"
          class="py-3 text-center border-b-2 transition"
          :class="activeTab === t.id ? 'border-black dark:border-white theme-text' : 'border-transparent theme-text-muted'"
        >
          {{ t.label }}
        </button>
      </div>

      <!-- STATUS BANNER -->
      <div
        v-if="banner.text"
        class="mx-5 mt-4 px-3.5 py-2.5 rounded-lg border text-xs font-medium flex items-start justify-between gap-2"
        :class="banner.type === 'error' ? 'border-red-500/40 bg-red-500/10 text-red-500' : 'theme-border theme-bg-sec'"
      >
        <span class="break-words">{{ banner.text }}</span>
        <button @click="banner.text = ''" class="text-[10px] font-bold opacity-70">✕</button>
      </div>

      <!-- CONTENT BODY -->
      <div class="flex-1 overflow-y-auto p-5 space-y-5">
        <!-- TAB 1: BULK GENERATE -->
        <div v-if="activeTab === 'bulk'" class="space-y-4">
          <div class="space-y-1.5">
            <label class="text-xs font-bold block">Topik / Ide Utama</label>
            <textarea
              v-model="bulkForm.topic"
              rows="3"
              placeholder="Contoh: Tips bangun personal branding di Threads untuk founder solo & kreator..."
              class="w-full rounded-xl border theme-border theme-bg-sec px-3.5 py-2.5 text-xs focus:outline-none"
            ></textarea>
          </div>

          <div class="space-y-1.5">
            <div class="flex items-center justify-between">
              <label class="text-xs font-bold">Jumlah Post Sekali Generate</label>
              <span class="text-[11px] theme-text-muted">Limit tier: {{ maxBulk }}</span>
            </div>
            <div class="grid grid-cols-5 gap-1.5">
              <button
                v-for="preset in [5, 10, 25, 50, 100]"
                :key="preset"
                type="button"
                @click="selectBulkCount(preset)"
                class="py-2 rounded-lg border text-xs font-bold transition"
                :class="[
                  bulkForm.count === preset
                    ? 'bg-black text-white dark:bg-white dark:text-black border-black dark:border-white'
                    : 'theme-border theme-bg-sec',
                  preset > maxBulk ? 'opacity-40' : ''
                ]"
              >
                {{ preset }}{{ preset > maxBulk ? ' 🔒' : '' }}
              </button>
            </div>
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-bold block">Ritme Auto-Schedule (Anti-Spam)</label>
            <select
              v-model="bulkForm.schedule_mode"
              class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2.5 text-xs font-medium"
            >
              <optgroup label="Target Harian (Jam Aktif WIB)">
                <option value="daily_10">10 Post / Hari (Merata di jam aktif)</option>
                <option value="daily_15">15 Post / Hari (Merata di jam aktif)</option>
                <option value="daily_20">20 Post / Hari (Merata di jam aktif)</option>
              </optgroup>
              <optgroup label="Jeda Waktu Tetap">
                <option value="every_15m">Setiap 15 Menit</option>
                <option value="every_30m">Setiap 30 Menit</option>
                <option value="every_45m">Setiap 45 Menit</option>
                <option value="every_1h">Setiap 1 Jam</option>
                <option value="every_2h">Setiap 2 Jam</option>
              </optgroup>
            </select>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div class="space-y-1.5">
              <label class="text-xs font-bold block">AI Provider</label>
              <select
                v-model="bulkForm.provider"
                @change="fetchProviderModels(bulkForm.provider, 'bulk')"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2.5 text-xs"
              >
                <option value="gemini">Gemini</option>
                <option value="groq">Groq</option>
              </select>
            </div>
            <div class="space-y-1.5">
              <label class="text-xs font-bold block">Specific Model</label>
              <select
                v-model="bulkForm.model_name"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2.5 text-xs"
              >
                <option value="">Default (Auto)</option>
                <option v-for="m in bulkModels" :key="m" :value="m">{{ m }}</option>
              </select>
            </div>
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-bold block">Gaya Bahasa</label>
            <select
              v-model="bulkForm.tone"
              class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2.5 text-xs"
            >
              <option value="Edukasi & Insight Kasual">Educational & Insight</option>
              <option value="Storytelling & Pengalaman">Storytelling</option>
              <option value="Tegas, Singkat & Contrarian">Contrarian / Tajam</option>
              <option value="Diskusi & Pertanyaan Interaktif">Interaktif / Tanya</option>
            </select>
          </div>

          <div v-if="runningJob" class="p-3.5 rounded-xl border theme-border theme-bg-sec space-y-2">
            <div class="flex items-center justify-between text-xs font-bold">
              <span>Memproses Batch AI...</span>
              <span>{{ runningJob.total_generated }} / {{ runningJob.total_requested }} post</span>
            </div>
            <div class="w-full h-2 rounded-full bg-zinc-200 dark:bg-zinc-800 overflow-hidden">
              <div
                class="h-full bg-black dark:bg-white transition-all duration-500"
                :style="{ width: Math.min(100, Math.round((runningJob.total_generated / runningJob.total_requested) * 100)) + '%' }"
              ></div>
            </div>
          </div>

          <button
            @click="startBulkGenerate"
            :disabled="isGenerating || !bulkForm.topic.trim()"
            class="w-full py-3 rounded-xl bg-black text-white dark:bg-white dark:text-black text-xs font-bold tracking-wide disabled:opacity-40 transition"
          >
            {{ isGenerating ? 'Sedang Menjadwalkan...' : `Generate & Jadwalkan ${bulkForm.count} Post` }}
          </button>

          <div v-if="previewPosts.length > 0" class="space-y-2 pt-2 border-t theme-border">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold">
                Terjadwal ({{ previewPosts.length }}) · -{{ formatTokens(lastUsedTokens) }} Tokens
              </span>
              <RouterLink
                to="/content/queue"
                @click="isOpen = false"
                class="text-[11px] font-bold underline"
              >
                Buka Antrean →
              </RouterLink>
            </div>
            <div
              v-for="(item, idx) in previewPosts.slice(0, 5)"
              :key="idx"
              class="p-3 rounded-xl border theme-border theme-bg-sec space-y-1"
            >
              <div class="text-[10px] font-bold theme-text-muted">{{ formatDate(item.scheduled_for) }}</div>
              <p class="text-xs whitespace-pre-wrap">{{ item.text }}</p>
            </div>
          </div>
        </div>

        <!-- TAB 2: AUTOPILOT & BYO TELEGRAM -->
        <div v-else-if="activeTab === 'autopilot'" class="space-y-4">
          <div class="p-3.5 rounded-xl border theme-border theme-bg-sec flex items-center justify-between">
            <div>
              <div class="text-xs font-bold">Mode Autopilot Harian</div>
              <p class="text-[11px] theme-text-muted">Otomatis isi antrean saat stok post menipis</p>
            </div>
            <input
              type="checkbox"
              v-model="configForm.is_active"
              class="w-5 h-5 accent-black dark:accent-white"
            />
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-bold block">Niche & Instruksi Autopilot</label>
            <textarea
              v-model="configForm.niche_prompt"
              rows="2"
              placeholder="Contoh: Bahas SaaS bootstrapping, produktivitas solo founder, dan insight growth Threads..."
              class="w-full rounded-xl border theme-border theme-bg-sec px-3.5 py-2.5 text-xs"
            ></textarea>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div class="space-y-1.5">
              <label class="text-xs font-bold block">AI Provider (Agent & TG)</label>
              <select
                v-model="configForm.provider"
                @change="fetchProviderModels(configForm.provider, 'config')"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              >
                <option value="gemini">Gemini</option>
                <option value="groq">Groq</option>
              </select>
            </div>
            <div class="space-y-1.5">
              <label class="text-xs font-bold block">Specific Model</label>
              <select
                v-model="configForm.model_name"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              >
                <option value="">Default (Auto)</option>
                <option v-for="m in configModels" :key="m" :value="m">{{ m }}</option>
              </select>
            </div>
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-bold block">Target Post per Hari (1–25)</label>
            <div class="grid grid-cols-5 gap-1.5">
              <button
                v-for="n in [5, 10, 15, 20]"
                :key="n"
                type="button"
                @click="configForm.posts_per_day = n"
                class="py-2 rounded-lg border text-xs font-bold"
                :class="configForm.posts_per_day === n ? 'bg-black text-white dark:bg-white dark:text-black' : 'theme-border theme-bg-sec'"
              >
                {{ n }}/hari
              </button>
              <input
                type="number"
                min="1"
                max="25"
                v-model.number="configForm.posts_per_day"
                class="rounded-lg border theme-border theme-bg-sec px-2 py-1.5 text-xs font-bold text-center"
              />
            </div>
          </div>

          <div class="grid grid-cols-3 gap-2.5">
            <div class="space-y-1">
              <label class="text-[11px] font-bold block">Mulai Jam (WIB)</label>
              <input
                type="number"
                min="0"
                max="23"
                v-model.number="configForm.active_start_hour"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              />
            </div>
            <div class="space-y-1">
              <label class="text-[11px] font-bold block">Selesai Jam</label>
              <input
                type="number"
                min="1"
                max="23"
                v-model.number="configForm.active_end_hour"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              />
            </div>
            <div class="space-y-1">
              <label class="text-[11px] font-bold block">Min. Stok</label>
              <input
                type="number"
                min="1"
                max="30"
                v-model.number="configForm.min_buffer_posts"
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              />
            </div>
          </div>

          <!-- BYO TELEGRAM BOT 2-ARAH & PERSONA -->
          <div class="p-4 rounded-xl border theme-border space-y-3">
            <div>
              <div class="text-xs font-bold">BYO Telegram Bot (Asisten 2-Arah)</div>
              <p class="text-[11px] theme-text-muted">
                Chat santai untuk diskusi, ganti akun (<code>/akun</code>), cek antrean, atau ketik topik untuk draft otomatis. Ketik <code>/menu</code> di Telegram.
              </p>
            </div>

            <div class="space-y-1.5">
              <label class="text-[11px] font-bold block">Telegram Bot Token</label>
              <input
                type="password"
                v-model="configForm.telegram_bot_token"
                placeholder="123456789:AAH..."
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              />
            </div>

            <div class="space-y-1.5">
              <label class="text-[11px] font-bold block">Telegram Chat ID (Dikunci hanya untukmu)</label>
              <div class="flex gap-2">
                <input
                  type="text"
                  v-model="configForm.telegram_chat_id"
                  placeholder="Contoh: 987654321"
                  class="flex-1 rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
                />
                <button
                  type="button"
                  @click="detectChatId"
                  :disabled="isDetectingTg || !configForm.telegram_bot_token"
                  class="px-3 py-2 rounded-xl border theme-border theme-bg-sec text-xs font-bold disabled:opacity-40"
                >
                  {{ isDetectingTg ? '...' : 'Deteksi' }}
                </button>
              </div>
            </div>

            <!-- CUSTOM PROMPT PERSONA -->
            <div class="space-y-1.5 pt-1 border-t theme-border">
              <label class="text-[11px] font-bold block">Custom Persona / Gaya Bicara Bot</label>
              <textarea
                v-model="configForm.bot_custom_prompt"
                rows="3"
                placeholder="Contoh: Kamu Ashley, asisten pribadi gue yang santai, pakai bahasa lo-gue, singkat, to-the-point, dan jago copywriting Threads."
                class="w-full rounded-xl border theme-border theme-bg-sec px-3 py-2 text-xs"
              ></textarea>
            </div>

            <!-- CUSTOM TOKEN BUDGET -->
            <div class="space-y-2 pt-1 border-t theme-border">
              <div class="flex items-center justify-between">
                <label class="text-[11px] font-bold">Kontrol Token Chat Telegram</label>
                <span class="text-[10px] theme-text-muted">Max {{ configForm.bot_max_output_tokens }} out</span>
              </div>
              <div class="grid grid-cols-3 gap-1.5">
                <button
                  type="button"
                  @click="applyTokenMode('hemat', 350, false)"
                  class="py-1.5 rounded-lg border text-[11px] font-bold"
                  :class="configForm.bot_token_mode === 'hemat' ? 'bg-black text-white dark:bg-white dark:text-black' : 'theme-border theme-bg-sec'"
                >
                  Hemat
                </button>
                <button
                  type="button"
                  @click="applyTokenMode('seimbang', 700, true)"
                  class="py-1.5 rounded-lg border text-[11px] font-bold"
                  :class="configForm.bot_token_mode === 'seimbang' ? 'bg-black text-white dark:bg-white dark:text-black' : 'theme-border theme-bg-sec'"
                >
                  Seimbang
                </button>
                <button
                  type="button"
                  @click="applyTokenMode('maksimal', 1800, true)"
                  class="py-1.5 rounded-lg border text-[11px] font-bold"
                  :class="configForm.bot_token_mode === 'maksimal' ? 'bg-black text-white dark:bg-white dark:text-black' : 'theme-border theme-bg-sec'"
                >
                  Maksimal
                </button>
              </div>
              <div class="grid grid-cols-2 gap-2 items-center">
                <div>
                  <label class="text-[10px] theme-text-muted block">Custom Max Output Tokens</label>
                  <input
                    type="number"
                    min="150"
                    max="4000"
                    step="50"
                    v-model.number="configForm.bot_max_output_tokens"
                    @input="configForm.bot_token_mode = 'custom'"
                    class="w-full rounded-lg border theme-border theme-bg-sec px-2.5 py-1.5 text-xs font-bold"
                  />
                </div>
                <label class="flex items-center gap-2 text-[11px] cursor-pointer pt-3">
                  <input type="checkbox" v-model="configForm.bot_use_rag" @change="configForm.bot_token_mode = 'custom'" />
                  <span>Pakai RAG di chat</span>
                </label>
              </div>
            </div>

            <div class="flex items-center justify-between pt-1 border-t theme-border">
              <label class="flex items-center gap-2 text-xs cursor-pointer">
                <input type="checkbox" v-model="configForm.telegram_notify_on_generate" />
                <span>Laporan jadwal otomatis</span>
              </label>
              <button
                type="button"
                @click="testTelegram"
                :disabled="!configForm.telegram_bot_token || !configForm.telegram_chat_id"
                class="text-xs font-bold underline disabled:opacity-40"
              >
                Tes Kirim
              </button>
            </div>
          </div>

          <button
            @click="saveConfig"
            :disabled="isSavingConfig"
            class="w-full py-3 rounded-xl bg-black text-white dark:bg-white dark:text-black text-xs font-bold disabled:opacity-40"
          >
            {{ isSavingConfig ? 'Menyimpan...' : 'Simpan & Aktifkan Bot Webhook' }}
          </button>
        </div>

        <!-- TAB 3: LOG AKTIVITAS -->
        <div v-else class="space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold">Riwayat Aktivitas & Token</span>
            <button @click="loadAgentState" class="text-[11px] font-bold underline">Refresh</button>
          </div>
          <div v-if="logs.length === 0" class="py-10 text-center text-xs theme-text-muted">
            Belum ada aktivitas AI Agent untuk akun ini.
          </div>
          <div
            v-for="log in logs"
            :key="log.id"
            class="p-3.5 rounded-xl border theme-border theme-bg-sec space-y-1"
          >
            <div class="flex items-center justify-between text-[10px] font-bold theme-text-muted">
              <span class="uppercase">{{ log.action_type }}</span>
              <span>{{ formatDate(log.created_at) }}</span>
            </div>
            <p class="text-xs font-medium">{{ log.summary }}</p>
            <div class="text-[10px] theme-text-muted">
              Token: {{ formatTokens(log.tokens_used) }} · Telegram: {{ log.telegram_sent ? 'Terkirim ✓' : 'Tidak aktif' }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useAccountStore } from '../stores/accounts'

const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'
const API_BASE = `${API_ROOT}/api/v1/agent`
const RAG_API_BASE = `${API_ROOT}/api/v1/rag`
const accountStore = useAccountStore()

const isOpen = ref(false)
const activeTab = ref<'bulk' | 'autopilot' | 'logs'>('bulk')
const tabs = [
  { id: 'bulk' as const, label: 'Bulk 5-100' },
  { id: 'autopilot' as const, label: 'Autopilot & Bot' },
  { id: 'logs' as const, label: 'Riwayat' },
]

const maxBulk = ref(10)
const tokenBalance = ref(0)
const lastUsedTokens = ref(0)
const isGenerating = ref(false)
const isSavingConfig = ref(false)
const isDetectingTg = ref(false)
const previewPosts = ref<Array<{ text: string; scheduled_for: string }>>([])
const logs = ref<any[]>([])
const jobs = ref<any[]>([])
const bulkModels = ref<string[]>([])
const configModels = ref<string[]>([])
let pollTimer: any = null

const banner = reactive({ text: '', type: 'info' as 'info' | 'error' })

const bulkForm = reactive({
  topic: '',
  count: 10,
  schedule_mode: 'daily_15',
  tone: 'Edukasi & Insight Kasual',
  provider: 'gemini',
  model_name: '',
})

const configForm = reactive({
  is_active: false,
  niche_prompt: '',
  tone: 'Edukasi & Insight Kasual',
  provider: 'gemini',
  model_name: '',
  posts_per_day: 10,
  active_start_hour: 7,
  active_end_hour: 22,
  min_buffer_posts: 5,
  telegram_bot_token: '',
  telegram_chat_id: '',
  telegram_notify_on_generate: true,
  bot_custom_prompt: '',
  bot_token_mode: 'hemat',
  bot_max_output_tokens: 350,
  bot_use_rag: false,
})

const runningJob = computed(() => jobs.value.find((j) => j.status === 'running') || null)

function applyTokenMode(mode: string, maxOut: number, useRag: boolean) {
  configForm.bot_token_mode = mode
  configForm.bot_max_output_tokens = maxOut
  configForm.bot_use_rag = useRag
}

function formatTokens(val: number) {
  return Number(val || 0).toLocaleString('id-ID')
}

function showBanner(text: string, type: 'info' | 'error' = 'info') {
  banner.text = text
  banner.type = type
}

function selectBulkCount(n: number) {
  if (n > maxBulk.value) {
    showBanner(`Paket saat ini maksimal ${maxBulk.value} post sekali generate. Upgrade untuk kapasitas lebih besar.`, 'error')
    return
  }
  banner.text = ''
  bulkForm.count = n
}

function formatDate(iso: string) {
  if (!iso) return ''
  return new Date(iso).toLocaleString('id-ID', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function fetchProviderModels(provider: string, target: 'bulk' | 'config') {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${RAG_API_BASE}/models/${provider}?account_id=${accId}`)
    if (!res.ok) return
    const data = await res.json()
    const list = (data.models || []).map((m: any) => (typeof m === 'string' ? m : m.id || m.name)).filter(Boolean)
    if (target === 'bulk') bulkModels.value = list
    else configModels.value = list
  } catch {
    // silent
  }
}

async function loadAgentState() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  tokenBalance.value = Number(accountStore.activeAccount?.credit_balance || 0)
  try {
    const res = await fetch(`${API_BASE}/config/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    maxBulk.value = data.max_bulk || 10
    if (typeof data.credit_balance === 'number') tokenBalance.value = data.credit_balance
    if (bulkForm.count > maxBulk.value) bulkForm.count = maxBulk.value
    logs.value = data.logs || []
    jobs.value = data.jobs || []

    if (data.config) {
      Object.assign(configForm, {
        is_active: !!data.config.is_active,
        niche_prompt: data.config.niche_prompt || '',
        tone: data.config.tone || 'Edukasi & Insight Kasual',
        provider: data.config.provider || 'gemini',
        model_name: data.config.model_name || '',
        posts_per_day: data.config.posts_per_day || 10,
        active_start_hour: data.config.active_start_hour ?? 7,
        active_end_hour: data.config.active_end_hour ?? 22,
        min_buffer_posts: data.config.min_buffer_posts || 5,
        telegram_bot_token: data.config.telegram_bot_token || '',
        telegram_chat_id: data.config.telegram_chat_id || '',
        telegram_notify_on_generate: data.config.telegram_notify_on_generate ?? true,
        bot_custom_prompt: data.config.bot_custom_prompt || '',
        bot_token_mode: data.config.bot_token_mode || 'hemat',
        bot_max_output_tokens: data.config.bot_max_output_tokens || 350,
        bot_use_rag: !!data.config.bot_use_rag,
      })
      if (!bulkForm.model_name && data.config.model_name) {
        bulkForm.provider = data.config.provider || 'gemini'
        bulkForm.model_name = data.config.model_name
      }
    }

    if (runningJob.value && !pollTimer) {
      pollTimer = setInterval(loadAgentState, 4000)
    } else if (!runningJob.value && pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  } catch {
    // silent
  }
}

async function openDrawer() {
  isOpen.value = true
  banner.text = ''
  await loadAgentState()
  await Promise.all([
    fetchProviderModels(bulkForm.provider, 'bulk'),
    fetchProviderModels(configForm.provider, 'config'),
  ])
}

async function startBulkGenerate() {
  const accId = accountStore.activeAccountId
  if (!accId || !bulkForm.topic.trim()) return
  isGenerating.value = true
  banner.text = ''
  previewPosts.value = []

  try {
    const res = await fetch(`${API_BASE}/bulk-generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        topic: bulkForm.topic,
        count: bulkForm.count,
        tone: bulkForm.tone,
        schedule_mode: bulkForm.schedule_mode,
        provider: bulkForm.provider,
        model_name: bulkForm.model_name || null,
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      showBanner(data.detail || 'Gagal generate bulk post', 'error')
      return
    }
    if (data.mode === 'sync') {
      previewPosts.value = data.posts || []
      lastUsedTokens.value = data.tokens_used || 0
      if (typeof data.remaining_tokens === 'number') tokenBalance.value = data.remaining_tokens
      showBanner(
        `Terjadwal ${data.scheduled_count} post (-${formatTokens(data.tokens_used)} Tokens)!`,
        'info'
      )
    } else {
      showBanner(data.message || 'Memproses batch di background...', 'info')
    }
    await loadAgentState()
  } catch (e: any) {
    showBanner(e.message || 'Terjadi kesalahan jaringan', 'error')
  } finally {
    isGenerating.value = false
  }
}

async function saveConfig() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  isSavingConfig.value = true
  banner.text = ''
  try {
    const res = await fetch(`${API_BASE}/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        ...configForm,
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      showBanner(data.detail || 'Gagal menyimpan pengaturan', 'error')
      return
    }
    if (data.webhook_connected) {
      showBanner('Tersimpan & Asisten Telegram 2-arah diperbarui!', 'info')
    } else if (configForm.telegram_bot_token && !data.webhook_connected) {
      showBanner(`Pengaturan tersimpan, namun webhook Telegram gagal: ${data.webhook_detail}`, 'error')
    } else {
      showBanner('Pengaturan AI Agent tersimpan.', 'info')
    }
  } catch (e: any) {
    showBanner(e.message || 'Gagal menyimpan', 'error')
  } finally {
    isSavingConfig.value = false
  }
}

async function detectChatId() {
  isDetectingTg.value = true
  banner.text = ''
  try {
    const res = await fetch(`${API_BASE}/telegram/detect`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bot_token: configForm.telegram_bot_token }),
    })
    const data = await res.json()
    if (!res.ok) {
      showBanner(data.detail || 'Gagal mendeteksi Chat ID', 'error')
      return
    }
    configForm.telegram_chat_id = data.chat_id
    showBanner(`Chat ID terdeteksi (${data.chat_title}) dari @${data.bot_username}. Klik Simpan.`, 'info')
  } catch (e: any) {
    showBanner(e.message || 'Gagal menghubungi Telegram', 'error')
  } finally {
    isDetectingTg.value = false
  }
}

async function testTelegram() {
  banner.text = ''
  try {
    const res = await fetch(`${API_BASE}/telegram/test`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        bot_token: configForm.telegram_bot_token,
        chat_id: configForm.telegram_chat_id,
        username: accountStore.activeAccount?.username || '',
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      showBanner(data.detail || 'Tes Telegram gagal', 'error')
      return
    }
    showBanner(data.message || 'Pesan tes terkirim!', 'info')
  } catch (e: any) {
    showBanner(e.message || 'Tes Telegram error', 'error')
  }
}

watch(
  () => accountStore.activeAccountId,
  (newId) => {
    if (newId) loadAgentState()
  },
  { immediate: true }
)

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

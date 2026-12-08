<template>
  <div class="space-y-4">
    <div v-if="banner.text" class="p-3 rounded-lg border theme-border theme-bg-sec text-xs">
      {{ banner.text }}
    </div>

            <!-- SHADCN SWITCH CARD -->
            <div class="p-3.5 rounded-lg border theme-border theme-bg-sec flex items-center justify-between gap-3">
              <div>
                <div class="text-xs font-semibold">Mode Autopilot Harian</div>
                <p class="text-[11px] theme-text-muted">Otomatis isi antrean saat stok jadwal menipis</p>
              </div>
              <button
                type="button"
                role="switch"
                :aria-checked="configForm.is_active"
                @click="configForm.is_active = !configForm.is_active"
                class="relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out"
                :class="configForm.is_active ? 'bg-zinc-950 dark:bg-white' : 'bg-zinc-300 dark:bg-zinc-700'"
              >
                <span
                  class="pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white dark:bg-zinc-950 shadow-xs transition duration-200 ease-in-out"
                  :class="configForm.is_active ? 'translate-x-4' : 'translate-x-0'"
                ></span>
              </button>
            </div>

            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Niche & Instruksi Autopilot</label>
              <textarea
                v-model="configForm.niche_prompt"
                rows="2"
                placeholder="Contoh: Bahas SaaS bootstrapping, produktivitas solo founder, dan insight growth Threads..."
                class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs focus:outline-none focus:ring-1 focus:ring-zinc-900 dark:focus:ring-zinc-100"
              ></textarea>
            </div>

            <!-- FORMAT POSTINGAN AUTOPILOT -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Format Postingan Autopilot</label>
              <div class="grid grid-cols-3 gap-1.5">
                <button
                  v-for="fmt in formatOptions"
                  :key="fmt.value"
                  type="button"
                  @click="configForm.post_format = fmt.value"
                  class="p-2 rounded-lg border text-left transition-all"
                  :class="configForm.post_format === fmt.value
                    ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white'
                    : 'theme-border theme-bg-sec hover:bg-zinc-500/10'"
                >
                  <div class="text-[11px] font-bold">{{ fmt.label }}</div>
                  <div class="text-[10px] opacity-75 leading-tight mt-0.5">{{ fmt.sub }}</div>
                </button>
              </div>
            </div>

            <!-- PROVIDER & MODEL (AUTOPILOT & TELEGRAM) -->
            <div class="grid grid-cols-2 gap-3">
              <div class="space-y-1.5 relative" @click.stop>
                <label class="text-xs font-medium block">AI Provider</label>
                <button
                  type="button"
                  @click="toggleDropdown('cfgProvider')"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between"
                >
                  <span class="capitalize font-medium">{{ configForm.provider }}</span>
                  <svg class="w-3.5 h-3.5 theme-text-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </button>
                <Transition name="dropdown-pop">
                  <div
                    v-if="openDropdown === 'cfgProvider'"
                    class="absolute left-0 right-0 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1"
                  >
                    <button
                      v-for="prov in ['gemini', 'groq']"
                      :key="prov"
                      type="button"
                      @click="selectProvider(prov, 'config')"
                      class="w-full px-3 py-2 text-left text-xs capitalize flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span>{{ prov }}</span>
                      <svg v-if="configForm.provider === prov" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                  </div>
                </Transition>
              </div>

              <div class="space-y-1.5 relative" @click.stop>
                <label class="text-xs font-medium block">Model Spesifik</label>
                <button
                  type="button"
                  @click="toggleDropdown('cfgModel')"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between"
                >
                  <span class="truncate font-mono text-[11px]">{{ configForm.model_name || 'Auto Default' }}</span>
                  <svg class="w-3.5 h-3.5 shrink-0 theme-text-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </button>
                <Transition name="dropdown-pop">
                  <div
                    v-if="openDropdown === 'cfgModel'"
                    class="absolute right-0 w-60 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1 max-h-52 overflow-y-auto"
                  >
                    <button
                      type="button"
                      @click="configForm.model_name = ''; openDropdown = null"
                      class="w-full px-3 py-2 text-left text-xs flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span>Auto Default</span>
                      <svg v-if="!configForm.model_name" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                    <button
                      v-for="m in configModels"
                      :key="m"
                      type="button"
                      @click="configForm.model_name = m; openDropdown = null"
                      class="w-full px-3 py-2 text-left text-[11px] font-mono flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span class="truncate pr-2">{{ m }}</span>
                      <svg v-if="configForm.model_name === m" class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                  </div>
                </Transition>
              </div>
            </div>

            <!-- TARGET POST PER HARI -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Target Post per Hari (1–25)</label>
              <div class="grid grid-cols-5 gap-1.5">
                <button
                  v-for="n in [5, 10, 15, 20]"
                  :key="n"
                  type="button"
                  @click="configForm.posts_per_day = n"
                  class="py-1.5 rounded-lg border text-xs font-mono font-semibold transition"
                  :class="configForm.posts_per_day === n ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950' : 'theme-border theme-bg-sec'"
                >
                  {{ n }}/hr
                </button>
                <input
                  type="number"
                  min="1"
                  max="25"
                  v-model.number="configForm.posts_per_day"
                  class="rounded-lg border theme-border theme-bg-sec px-2 py-1.5 text-xs font-mono font-semibold text-center"
                />
              </div>
            </div>

            <div class="grid grid-cols-4 gap-2.5">
              <div class="space-y-1">
                <label class="text-[11px] font-medium block">Mulai Jam</label>
                <input
                  type="number"
                  min="0"
                  max="23"
                  v-model.number="configForm.active_start_hour"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-1.5 text-xs font-mono"
                />
              </div>
              <div class="space-y-1">
                <label class="text-[11px] font-medium block">Selesai Jam</label>
                <input
                  type="number"
                  min="1"
                  max="23"
                  v-model.number="configForm.active_end_hour"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-1.5 text-xs font-mono"
                />
              </div>
              <div class="space-y-1">
                <label class="text-[11px] font-medium block">Min. Stok</label>
                <input
                  type="number"
                  min="1"
                  max="30"
                  v-model.number="configForm.min_buffer_posts"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-1.5 text-xs font-mono"
                />
              </div>
            </div>

            <!-- LIVE PREVIEW ESTIMASI JAM POSTING -->
            <div class="p-3 rounded-lg border theme-border theme-bg-sec text-[11px] leading-relaxed">
              <span class="font-semibold">Estimasi Ritme Jadwal:</span>
              {{ autopilotScheduleSummary }}
            </div>

            <!-- BYO TELEGRAM BOT CARD -->
            <div class="p-4 rounded-lg border theme-border space-y-3">
              <div class="flex items-center gap-2">
                <svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="m22 2-7 20-4-9-9-4Z" />
                  <path d="M22 2 11 13" />
                </svg>
                <div>
                  <div class="text-xs font-semibold">BYO Telegram Bot (Asisten 2-Arah)</div>
                  <p class="text-[11px] theme-text-muted">
                    Gunakan perintah <code class="font-mono">/menu</code> atau <code class="font-mono">/akun</code> di chat Telegram.
                  </p>
                </div>
              </div>

              <div class="space-y-1.5">
                <label class="text-[11px] font-medium block">Telegram Bot Token</label>
                <input
                  type="password"
                  v-model="configForm.telegram_bot_token"
                  placeholder="123456789:AAH..."
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs font-mono"
                />
              </div>

              <div class="space-y-1.5">
                <label class="text-[11px] font-medium block">Telegram Chat ID</label>
                <div class="flex gap-2">
                  <input
                    type="text"
                    v-model="configForm.telegram_chat_id"
                    placeholder="Contoh: 987654321"
                    class="flex-1 rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs font-mono"
                  />
                  <button
                    type="button"
                    @click="detectChatId"
                    :disabled="isDetectingTg || !configForm.telegram_bot_token"
                    class="px-3 py-2 rounded-lg border theme-border theme-bg-sec text-xs font-semibold hover:bg-zinc-500/10 disabled:opacity-40 transition"
                  >
                    {{ isDetectingTg ? 'Mendeteksi...' : 'Deteksi' }}
                  </button>
                </div>
              </div>

              <div class="space-y-1.5 pt-2 border-t theme-border">
                <label class="text-[11px] font-medium block">Custom Persona Bot</label>
                <textarea
                  v-model="configForm.bot_custom_prompt"
                  rows="2"
                  placeholder="Contoh: Kamu Ashley, asisten pribadi gue yang santai, pakai bahasa lo-gue, singkat, dan to-the-point."
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs"
                ></textarea>
              </div>

              <!-- TOKEN BUDGET CONTROLS -->
              <div class="space-y-2 pt-2 border-t theme-border">
                <div class="flex items-center justify-between">
                  <label class="text-[11px] font-medium">Kontrol Token Chat Telegram</label>
                  <span class="text-[10px] font-mono theme-text-muted">Max {{ configForm.bot_max_output_tokens }} out</span>
                </div>
                <div class="grid grid-cols-4 gap-1.5">
                  <button
                    type="button"
                    @click="applyTokenMode('hemat', 350, false)"
                    class="py-1.5 rounded-lg border text-[11px] font-semibold transition"
                    :class="configForm.bot_token_mode === 'hemat' ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950' : 'theme-border theme-bg-sec'"
                  >
                    Hemat
                  </button>
                  <button
                    type="button"
                    @click="applyTokenMode('seimbang', 700, true)"
                    class="py-1.5 rounded-lg border text-[11px] font-semibold transition"
                    :class="configForm.bot_token_mode === 'seimbang' ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950' : 'theme-border theme-bg-sec'"
                  >
                    Seimbang
                  </button>
                  <button
                    type="button"
                    @click="applyTokenMode('maksimal', 1800, true)"
                    class="py-1.5 rounded-lg border text-[11px] font-semibold transition"
                    :class="configForm.bot_token_mode === 'maksimal' ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950' : 'theme-border theme-bg-sec'"
                  >
                    Maksimal
                  </button>
                </div>

                <div class="grid grid-cols-2 gap-2.5 items-center pt-1">
                  <div>
                    <label class="text-[10px] theme-text-muted block mb-1">Max Output Tokens</label>
                    <input
                      type="number"
                      min="150"
                      max="4000"
                      step="50"
                      v-model.number="configForm.bot_max_output_tokens"
                      @input="configForm.bot_token_mode = 'custom'"
                      class="w-full rounded-lg border theme-border theme-bg-sec px-2.5 py-1.5 text-xs font-mono font-semibold"
                    />
                  </div>
                  <div class="flex items-center justify-between pt-4">
                    <span class="text-[11px]">Konteks RAG</span>
                    <button
                      type="button"
                      role="switch"
                      :aria-checked="configForm.bot_use_rag"
                      @click="configForm.bot_use_rag = !configForm.bot_use_rag; configForm.bot_token_mode = 'custom'"
                      class="relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200"
                      :class="configForm.bot_use_rag ? 'bg-zinc-950 dark:bg-white' : 'bg-zinc-300 dark:bg-zinc-700'"
                    >
                      <span
                        class="pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white dark:bg-zinc-950 transition duration-200"
                        :class="configForm.bot_use_rag ? 'translate-x-4' : 'translate-x-0'"
                      ></span>
                    </button>
                  </div>
                </div>
              </div>

              <div class="flex items-center justify-between pt-2 border-t theme-border">
                <div class="flex items-center gap-2">
                  <button
                    type="button"
                    role="switch"
                    :aria-checked="configForm.telegram_notify_on_generate"
                    @click="configForm.telegram_notify_on_generate = !configForm.telegram_notify_on_generate"
                    class="relative inline-flex h-4 w-7 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200"
                    :class="configForm.telegram_notify_on_generate ? 'bg-zinc-950 dark:bg-white' : 'bg-zinc-300 dark:bg-zinc-700'"
                  >
                    <span
                      class="pointer-events-none inline-block h-3 w-3 transform rounded-full bg-white dark:bg-zinc-950 transition duration-200"
                      :class="configForm.telegram_notify_on_generate ? 'translate-x-3' : 'translate-x-0'"
                    ></span>
                  </button>
                  <span class="text-xs">Laporan jadwal</span>
                </div>
                <button
                  type="button"
                  @click="testTelegram"
                  :disabled="isTestingTg || !configForm.telegram_bot_token || !configForm.telegram_chat_id"
                  class="text-xs font-semibold underline underline-offset-4 disabled:opacity-40 inline-flex items-center gap-1.5"
                >
                  <svg v-if="isTestingTg" class="w-3 h-3 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <path d="M21 12a9 9 0 1 1-6.219-8.56" />
                  </svg>
                  {{ isTestingTg ? 'Mengirim tes...' : 'Tes Kirim' }}
                </button>
              </div>
            </div>

            <button
              type="button"
              @click="saveConfig"
              :disabled="isSavingConfig"
              class="w-full py-2.5 px-4 rounded-lg bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 text-xs font-semibold hover:opacity-90 disabled:opacity-40 transition"
            >
              {{ isSavingConfig ? 'Menyimpan...' : 'Simpan & Aktifkan Bot Webhook' }}
            </button>
          

  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAccountStore } from '../stores/accounts'
import { useNotify } from '../composables/useNotify'

const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'
const API_BASE = `${API_ROOT}/api/v1/agent`
const { locale: i18nLocale } = useI18n()
const $locale = computed(() => i18nLocale.value)
const accountStore = useAccountStore()
const { showToast } = useNotify()
const openDropdown = ref<string | null>(null)
const banner = reactive({ text: '', type: 'info' as 'info' | 'error' })

function toggleDropdown(name: string) {
  openDropdown.value = openDropdown.value === name ? null : name
}

function closeDropdowns() {
  openDropdown.value = null
}

function formatTokens(n?: number) {
  return Number(n || 0).toLocaleString('id-ID')
}

function formatDate(iso?: string) {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleString('id-ID', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return iso
  }
}

onMounted(() => window.addEventListener('click', closeDropdowns))
onUnmounted(() => window.removeEventListener('click', closeDropdowns))

const formatOptions = [
  { value: 'auto', label: 'Otomatis', sub: 'Campur single & stack' },
  { value: 'single', label: 'Single Post', sub: '1 post ringkas (<450)' },
  { value: 'thread', label: 'Utasan Stack', sub: 'Panjang 2-4 part berantai' },
]

const autopilotScheduleSummary = computed(() => {
  const start = Math.max(0, Math.min(23, Number(configForm.active_start_hour) || 7))
  const end = Math.max(start + 1, Math.min(23, Number(configForm.active_end_hour) || 22))
  const count = Math.max(1, Math.min(25, Number(configForm.posts_per_day) || 10))
  const minBuf = Math.max(1, Number(configForm.min_buffer_posts) || 5)
  const totalMinutes = (end - start) * 60
  const intervalMin = Math.max(15, Math.round(totalMinutes / count))
  const startStr = String(start).padStart(2, '0') + ':00'
  const endStr = String(end).padStart(2, '0') + ':00'
  return `1 post setiap ±${intervalMin} menit antara ${startStr} – ${endStr} WIB (worker mengecek tiap 15 menit dan otomatis mengisi ${count} post baru saat stok < ${minBuf}).`
})

const configForm = reactive({
  is_active: false,
  niche_prompt: '',
  post_format: 'auto',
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

const isSavingConfig = ref(false)
const isDetectingTg = ref(false)
const isTestingTg = ref(false)
const configModels = ref<string[]>([])

const AP_CFG_CACHE_PREFIX = 'ixiera_ap_cfg_v1_'
const MODELS_CACHE_PREFIX = 'ixiera_models_cache_v1_'

function applyConfigPayload(cfg: any, preserveLocalNonEmpty = false) {
  if (!cfg) return
  const prov = cfg.provider || cfg.ai_provider || configForm.provider || 'gemini'
  const savedModel = cfg.model_name || (preserveLocalNonEmpty ? configForm.model_name : '')
  const nextToken = cfg.telegram_bot_token || (preserveLocalNonEmpty ? configForm.telegram_bot_token : '')
  const nextChatId = cfg.telegram_chat_id || (preserveLocalNonEmpty ? configForm.telegram_chat_id : '')
  Object.assign(configForm, {
    is_active: cfg.is_active !== undefined ? Boolean(cfg.is_active) : configForm.is_active,
    niche_prompt: cfg.niche_prompt ?? configForm.niche_prompt ?? '',
    post_format: cfg.post_format || configForm.post_format || 'auto',
    tone: cfg.tone || configForm.tone || 'Edukasi & Insight Kasual',
    provider: prov,
    model_name: savedModel,
    posts_per_day: Number(cfg.posts_per_day || configForm.posts_per_day || 10),
    active_start_hour: Number(cfg.active_start_hour ?? configForm.active_start_hour ?? 7),
    active_end_hour: Number(cfg.active_end_hour ?? configForm.active_end_hour ?? 22),
    min_buffer_posts: Number(cfg.min_buffer_posts ?? configForm.min_buffer_posts ?? 5),
    telegram_bot_token: nextToken,
    telegram_chat_id: nextChatId,
    telegram_notify_on_generate: cfg.telegram_notify_on_generate !== undefined ? Boolean(cfg.telegram_notify_on_generate) : configForm.telegram_notify_on_generate,
    bot_custom_prompt: cfg.bot_custom_prompt ?? configForm.bot_custom_prompt ?? '',
    bot_token_mode: cfg.bot_token_mode || configForm.bot_token_mode || 'hemat',
    bot_max_output_tokens: Number(cfg.bot_max_output_tokens || configForm.bot_max_output_tokens || 350),
    bot_use_rag: cfg.bot_use_rag !== undefined ? Boolean(cfg.bot_use_rag) : configForm.bot_use_rag,
  })
  if (savedModel && !configModels.value.includes(savedModel)) {
    configModels.value = [savedModel, ...configModels.value]
  }
}

async function loadModels(prov: string) {
  const base = [...(DEFAULT_MODELS_BY_PROVIDER[prov] || [])]
  if (configForm.model_name && configForm.provider === prov && !base.includes(configForm.model_name)) {
    base.unshift(configForm.model_name)
  }
  configModels.value = base

  const cacheKey = `${MODELS_CACHE_PREFIX}${prov}`
  try {
    const cachedRaw = localStorage.getItem(cacheKey)
    if (cachedRaw) {
      const cachedList = JSON.parse(cachedRaw)
      if (Array.isArray(cachedList) && cachedList.length > 0) {
        configModels.value = Array.from(new Set<string>([...base, ...cachedList]))
      }
    }
  } catch {}

  const fresh = await fetchMergedModels(prov, accountStore.activeAccountId)
  const mergedFresh = new Set<string>([
    ...(configForm.model_name && configForm.provider === prov ? [configForm.model_name] : []),
    ...fresh,
  ])
  configModels.value = Array.from(mergedFresh)
  try {
    localStorage.setItem(cacheKey, JSON.stringify(configModels.value))
  } catch {}
}

async function selectProvider(prov: string, _target: 'bulk' | 'config') {
  configForm.provider = prov
  configForm.model_name = ''
  openDropdown.value = null
  await loadModels(prov)
}

async function loadConfig() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  const cacheKey = `${AP_CFG_CACHE_PREFIX}${accId}`
  try {
    const cachedRaw = localStorage.getItem(cacheKey)
    if (cachedRaw) {
      applyConfigPayload(JSON.parse(cachedRaw))
    }
  } catch {}

  try {
    const res = await fetch(`${API_BASE}/config/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    if (data.config) {
      applyConfigPayload(data.config)
      try {
        localStorage.setItem(cacheKey, JSON.stringify(data.config))
      } catch {}
      await loadModels(configForm.provider)
    }
  } catch {}
}

async function detectChatId() {
  if (!configForm.telegram_bot_token) return
  isDetectingTg.value = true
  banner.text = ''
  try {
    const res = await fetch(`${API_BASE}/telegram/detect`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bot_token: configForm.telegram_bot_token }),
    })
    const data = await res.json()
    if (res.ok && data.chat_id) {
      configForm.telegram_chat_id = String(data.chat_id)
      const msg = `Chat ID terdeteksi: ${data.chat_id}`
      banner.type = 'info'
      banner.text = msg
      showToast(msg, 'success')
    } else {
      const msg = data.detail || 'Kirim /start ke bot terlebih dahulu lalu klik Deteksi.'
      banner.type = 'error'
      banner.text = msg
      showToast(msg, 'error')
    }
  } catch (e: any) {
    const msg = e?.message || 'Gagal mendeteksi Chat ID.'
    banner.type = 'error'
    banner.text = msg
    showToast(msg, 'error')
  } finally {
    isDetectingTg.value = false
  }
}

async function saveConfig() {
  const accId = accountStore.activeAccountId
  if (!accId) {
    showToast('Akun aktif belum dipilih.', 'error')
    return
  }
  isSavingConfig.value = true
  banner.text = ''
  try {
    const res = await fetch(`${API_BASE}/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        ...configForm,
        ai_provider: configForm.provider,
      }),
    })
    const data = await res.json()
    if (res.ok) {
      const mergedCfg = { ...configForm, ...(data.config || {}), ai_provider: configForm.provider }
      if (!mergedCfg.telegram_bot_token && configForm.telegram_bot_token) {
        mergedCfg.telegram_bot_token = configForm.telegram_bot_token
      }
      if (!mergedCfg.telegram_chat_id && configForm.telegram_chat_id) {
        mergedCfg.telegram_chat_id = configForm.telegram_chat_id
      }
      applyConfigPayload(mergedCfg, true)
      try {
        localStorage.setItem(`${AP_CFG_CACHE_PREFIX}${accId}`, JSON.stringify({ ...configForm, ai_provider: configForm.provider }))
      } catch {}
      const msg = data.message || 'Pengaturan Autopilot & Bot tersimpan.'
      banner.type = 'info'
      banner.text = msg
      showToast(msg, 'success')
    } else {
      const msg = data.detail || 'Gagal menyimpan pengaturan.'
      banner.type = 'error'
      banner.text = msg
      showToast(msg, 'error')
    }
  } catch (e: any) {
    const msg = e?.message || 'Gagal terhubung ke server saat menyimpan.'
    banner.type = 'error'
    banner.text = msg
    showToast(msg, 'error')
  } finally {
    isSavingConfig.value = false
  }
}

onMounted(async () => {
  await loadModels(configForm.provider)
  await loadConfig()
})
watch(() => accountStore.activeAccountId, loadConfig)

function applyTokenMode(mode: 'hemat' | 'seimbang' | 'maksimal', maxTokens: number, ragEnabled: boolean) {
  ;(configForm as any).bot_token_mode = mode
  ;(configForm as any).bot_max_output_tokens = maxTokens
  ;(configForm as any).bot_use_rag = ragEnabled
  ;(configForm as any).bot_rag_enabled = ragEnabled
}

async function testTelegram() {
  const accId = accountStore.activeAccountId
  if (!accId || !configForm.telegram_bot_token || !configForm.telegram_chat_id) {
    showToast('Isi Bot Token dan Chat ID terlebih dahulu.', 'error')
    return
  }
  isTestingTg.value = true
  banner.text = ''
  try {
    const res = await fetch(`${API_ROOT}/api/v1/assistant/notifications/send-report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        event_key: 'daily_dashboard_report',
        bot_token: configForm.telegram_bot_token,
        chat_id: configForm.telegram_chat_id,
      }),
    })
    const data = await res.json()
    if (res.ok && data.sent) {
      const msg = 'Pesan tes Telegram terkirim!'
      banner.type = 'info'
      banner.text = msg
      showToast(msg, 'success')
    } else {
      const msg = data.reason || data.detail || 'Gagal mengirim tes Telegram.'
      banner.type = 'error'
      banner.text = msg
      showToast(msg, 'error')
    }
  } catch (e: any) {
    const msg = e?.message || 'Gagal mengirim tes Telegram.'
    banner.type = 'error'
    banner.text = msg
    showToast(msg, 'error')
  } finally {
    isTestingTg.value = false
  }
}


const DEFAULT_MODELS_BY_PROVIDER: Record<string, string[]> = {
  gemini: [
    'gemini-3.8-flash',
    'gemini-3.6-flash',
    'gemini-3.5-flash-lite',
    'gemini-3.1-flash-lite',
    'gemini-3.1-pro',
  ],
  groq: [
    'llama-3.3-70b-versatile',
    'llama-3.1-8b-instant',
    'gemma2-9b-it',
  ],
}

async function fetchMergedModels(prov: string, accId?: string | null): Promise<string[]> {
  const base = DEFAULT_MODELS_BY_PROVIDER[prov] || []
  const merged = new Set<string>(base)
  try {
    if (accId) {
      const r1 = await fetch(`${API_ROOT}/api/v1/rag/models/${encodeURIComponent(prov)}?account_id=${encodeURIComponent(accId)}`)
      if (r1.ok) {
        const d1 = await r1.json()
        for (const item of (d1.models || [])) {
          const name = typeof item === 'string' ? item : (item?.id || item?.name || '')
          if (name) merged.add(name)
        }
      }
    }
  } catch {}
  try {
    const r2 = await fetch(`${API_BASE}/models?provider=${encodeURIComponent(prov)}`)
    if (r2.ok) {
      const d2 = await r2.json()
      for (const item of (d2.models || [])) {
        const name = typeof item === 'string' ? item : (item?.id || item?.name || '')
        if (name) merged.add(name)
      }
    }
  } catch {}
  return Array.from(merged)
}

</script>

<style scoped>
.fade-backdrop-enter-active,
.fade-backdrop-leave-active {
  transition: opacity 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}
.fade-backdrop-enter-from,
.fade-backdrop-leave-to {
  opacity: 0;
}

.slide-drawer-enter-active,
.slide-drawer-leave-active {
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.slide-drawer-enter-from,
.slide-drawer-leave-to {
  transform: translateX(100%);
}

.dropdown-pop-enter-active,
.dropdown-pop-leave-active {
  transition: opacity 0.15s ease, transform 0.15s cubic-bezier(0.16, 1, 0.3, 1);
}
.dropdown-pop-enter-from,
.dropdown-pop-leave-to {
  opacity: 0;
  transform: translateY(-4px) scale(0.98);
}

.fade-alert-enter-active,
.fade-alert-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.fade-alert-enter-from,
.fade-alert-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

</style>

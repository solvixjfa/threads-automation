<template>
  <div class="space-y-4">
    <div v-if="banner.text" class="p-3 rounded-lg border theme-border theme-bg-sec text-xs">
      {{ banner.text }}
    </div>

            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Topik atau Ide Utama</label>
              <textarea
                v-model="bulkForm.topic"
                rows="3"
                placeholder="Contoh: Tips membangun personal branding di Threads untuk solo founder dan kreator..."
                class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs leading-relaxed placeholder:opacity-50 focus:outline-none focus:ring-1 focus:ring-zinc-900 dark:focus:ring-zinc-100 transition"
              ></textarea>
            </div>

            <!-- FORMAT POSTINGAN: SINGLE VS UTASAN STACK -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Format Postingan</label>
              <div class="grid grid-cols-3 gap-1.5">
                <button
                  v-for="fmt in formatOptions"
                  :key="fmt.value"
                  type="button"
                  @click="bulkForm.post_format = fmt.value"
                  class="p-2 rounded-lg border text-left transition-all"
                  :class="bulkForm.post_format === fmt.value
                    ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white'
                    : 'theme-border theme-bg-sec hover:bg-zinc-500/10'"
                >
                  <div class="text-[11px] font-bold">{{ fmt.label }}</div>
                  <div class="text-[10px] opacity-75 leading-tight mt-0.5">{{ fmt.sub }}</div>
                </button>
              </div>
            </div>

            <!-- JUMLAH POST -->
            <div class="space-y-1.5">
              <div class="flex items-center justify-between">
                <label class="text-xs font-medium">Jumlah Post Sekali Generate</label>
                <span class="text-[11px] font-mono theme-text-muted">Max tier: {{ maxBulk }}</span>
              </div>
              <div class="grid grid-cols-5 gap-1.5">
                <button
                  v-for="preset in [5, 10, 25, 50, 100]"
                  :key="preset"
                  type="button"
                  @click="selectBulkCount(preset)"
                  class="py-2 rounded-lg border text-xs font-mono font-semibold inline-flex items-center justify-center gap-1 transition-all duration-150"
                  :class="[
                    bulkForm.count === preset
                      ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white'
                      : 'theme-border theme-bg-sec hover:bg-zinc-500/10',
                    preset > maxBulk ? 'opacity-40' : ''
                  ]"
                >
                  <span>{{ preset }}</span>
                  <svg v-if="preset > maxBulk" class="w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" />
                    <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                  </svg>
                </button>
              </div>
            </div>

            <!-- CUSTOM SHADCN DROPDOWN: RITME JADWAL -->
            <div class="space-y-1.5 relative" @click.stop>
              <label class="text-xs font-medium block">Ritme Auto-Schedule</label>
              <button
                type="button"
                @click="toggleDropdown('schedule')"
                class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between hover:bg-zinc-500/5 transition"
              >
                <span class="truncate">{{ selectedScheduleLabel }}</span>
                <svg
                  class="w-3.5 h-3.5 theme-text-muted transition-transform duration-200"
                  :class="openDropdown === 'schedule' ? 'rotate-180' : ''"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <path d="m6 9 6 6 6-6" />
                </svg>
              </button>
              <Transition name="dropdown-pop">
                <div
                  v-if="openDropdown === 'schedule'"
                  class="absolute left-0 right-0 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1 max-h-56 overflow-y-auto"
                >
                  <button
                    v-for="opt in scheduleOptions"
                    :key="opt.value"
                    type="button"
                    @click="bulkForm.schedule_mode = opt.value; openDropdown = null"
                    class="w-full px-3 py-2 text-left text-xs flex items-center justify-between hover:bg-zinc-500/10 transition"
                  >
                    <div>
                      <div class="font-medium">{{ opt.label }}</div>
                      <div class="text-[10px] theme-text-muted">{{ opt.sub }}</div>
                    </div>
                    <svg
                      v-if="bulkForm.schedule_mode === opt.value"
                      class="w-3.5 h-3.5 shrink-0"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2.5"
                    >
                      <path d="M20 6 9 17l-5-5" />
                    </svg>
                  </button>
                </div>
              </Transition>
            </div>

            <!-- CUSTOM SHADCN DROPDOWNS: PROVIDER & MODEL -->
            <div class="grid grid-cols-2 gap-3">
              <!-- Provider -->
              <div class="space-y-1.5 relative" @click.stop>
                <label class="text-xs font-medium block">AI Provider</label>
                <button
                  type="button"
                  @click="toggleDropdown('bulkProvider')"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between hover:bg-zinc-500/5 transition"
                >
                  <span class="capitalize font-medium">{{ bulkForm.provider }}</span>
                  <svg
                    class="w-3.5 h-3.5 theme-text-muted transition-transform duration-200"
                    :class="openDropdown === 'bulkProvider' ? 'rotate-180' : ''"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </button>
                <Transition name="dropdown-pop">
                  <div
                    v-if="openDropdown === 'bulkProvider'"
                    class="absolute left-0 right-0 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1"
                  >
                    <button
                      v-for="prov in ['gemini', 'groq']"
                      :key="prov"
                      type="button"
                      @click="selectProvider(prov, 'bulk')"
                      class="w-full px-3 py-2 text-left text-xs capitalize flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span>{{ prov }}</span>
                      <svg v-if="bulkForm.provider === prov" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                  </div>
                </Transition>
              </div>

              <!-- Model -->
              <div class="space-y-1.5 relative" @click.stop>
                <label class="text-xs font-medium block">Model Spesifik</label>
                <button
                  type="button"
                  @click="toggleDropdown('bulkModel')"
                  class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between hover:bg-zinc-500/5 transition"
                >
                  <span class="truncate font-mono text-[11px]">{{ bulkForm.model_name || 'Auto Default' }}</span>
                  <svg
                    class="w-3.5 h-3.5 shrink-0 theme-text-muted transition-transform duration-200"
                    :class="openDropdown === 'bulkModel' ? 'rotate-180' : ''"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </button>
                <Transition name="dropdown-pop">
                  <div
                    v-if="openDropdown === 'bulkModel'"
                    class="absolute right-0 w-60 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1 max-h-52 overflow-y-auto"
                  >
                    <button
                      type="button"
                      @click="bulkForm.model_name = ''; openDropdown = null"
                      class="w-full px-3 py-2 text-left text-xs flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span>Auto Default</span>
                      <svg v-if="!bulkForm.model_name" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                    <button
                      v-for="m in bulkModels"
                      :key="m"
                      type="button"
                      @click="bulkForm.model_name = m; openDropdown = null"
                      class="w-full px-3 py-2 text-left text-[11px] font-mono flex items-center justify-between hover:bg-zinc-500/10"
                    >
                      <span class="truncate pr-2">{{ m }}</span>
                      <svg v-if="bulkForm.model_name === m" class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <path d="M20 6 9 17l-5-5" />
                      </svg>
                    </button>
                  </div>
                </Transition>
              </div>
            </div>

            <!-- CUSTOM SHADCN DROPDOWN: GAYA BAHASA -->
            <div class="space-y-1.5 relative" @click.stop>
              <label class="text-xs font-medium block">Gaya Bahasa Konten</label>
              <button
                type="button"
                @click="toggleDropdown('tone')"
                class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs flex items-center justify-between hover:bg-zinc-500/5 transition"
              >
                <span class="truncate">{{ selectedToneLabel }}</span>
                <svg
                  class="w-3.5 h-3.5 theme-text-muted transition-transform duration-200"
                  :class="openDropdown === 'tone' ? 'rotate-180' : ''"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <path d="m6 9 6 6 6-6" />
                </svg>
              </button>
              <Transition name="dropdown-pop">
                <div
                  v-if="openDropdown === 'tone'"
                  class="absolute left-0 right-0 mt-1 z-30 rounded-lg border theme-border theme-bg shadow-xl py-1"
                >
                  <button
                    v-for="t in toneOptions"
                    :key="t.value"
                    type="button"
                    @click="bulkForm.tone = t.value; openDropdown = null"
                    class="w-full px-3 py-2 text-left text-xs flex items-center justify-between hover:bg-zinc-500/10"
                  >
                    <span>{{ t.label }}</span>
                    <svg v-if="bulkForm.tone === t.value" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                      <path d="M20 6 9 17l-5-5" />
                    </svg>
                  </button>
                </div>
              </Transition>
            </div>

            <!-- PROGRESS BAR FOR LARGE JOBS -->
            <div v-if="runningJob" class="p-3.5 rounded-lg border theme-border theme-bg-sec space-y-2">
              <div class="flex items-center justify-between text-xs font-medium">
                <span class="inline-flex items-center gap-1.5">
                  <svg class="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 12a9 9 0 1 1-6.219-8.56" />
                  </svg>
                  Memproses Batch AI...
                </span>
                <span class="font-mono">{{ runningJob.total_generated }}/{{ runningJob.total_requested }}</span>
              </div>
              <div class="w-full h-1.5 rounded-full bg-zinc-200 dark:bg-zinc-800 overflow-hidden">
                <div
                  class="h-full bg-zinc-950 dark:bg-white transition-all duration-500 ease-out"
                  :style="{ width: Math.min(100, Math.round((runningJob.total_generated / runningJob.total_requested) * 100)) + '%' }"
                ></div>
              </div>
            </div>

            <!-- PRIMARY ACTION BUTTON -->
            <button
              type="button"
              @click="startBulkGenerate"
              :disabled="isGenerating || !bulkForm.topic.trim()"
              class="w-full py-2.5 px-4 rounded-lg bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 text-xs font-semibold inline-flex items-center justify-center gap-2 hover:opacity-90 disabled:opacity-40 transition-all"
            >
              <svg v-if="isGenerating" class="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <path d="M21 12a9 9 0 1 1-6.219-8.56" />
              </svg>
              <span>{{ isGenerating ? 'Sedang Menjadwalkan...' : `Generate & Jadwalkan ${bulkForm.count} Post` }}</span>
            </button>

            <!-- PREVIEW HASIL -->
            <div v-if="previewPosts.length > 0" class="space-y-2 pt-3 border-t theme-border">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold">
                  Terjadwal ({{ previewPosts.length }}) · -{{ formatTokens(lastUsedTokens) }} tokens
                </span>
                <RouterLink
                  to="/content/queue"
                  @click="isOpen = false"
                  class="text-[11px] font-semibold underline underline-offset-4"
                >
                  Buka Antrean
                </RouterLink>
              </div>
              <div
                v-for="(item, idx) in previewPosts.slice(0, 5)"
                :key="idx"
                class="p-3 rounded-lg border theme-border theme-bg-sec space-y-1.5"
              >
                <div class="flex items-center justify-between gap-2 text-[10px] font-mono theme-text-muted">
                  <span>{{ formatDate(item.scheduled_for) }}</span>
                  <span v-if="(item.parts_count || 1) > 1" class="px-1.5 py-0.5 rounded border theme-border font-semibold">
                    Utasan {{ item.parts_count }} Part
                  </span>
                </div>
                <p class="text-xs whitespace-pre-wrap leading-relaxed">{{ cleanDisplayPreview(item.text) }}</p>
              </div>
            </div>
          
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

const scheduleOptions = [
  { value: 'daily_10', label: '10 Post / Hari', sub: 'Merata di jam aktif WIB' },
  { value: 'daily_15', label: '15 Post / Hari', sub: 'Merata di jam aktif WIB' },
  { value: 'daily_20', label: '20 Post / Hari', sub: 'Merata di jam aktif WIB' },
  { value: 'every_15m', label: 'Setiap 15 Menit', sub: 'Jeda waktu tetap' },
  { value: 'every_30m', label: 'Setiap 30 Menit', sub: 'Jeda waktu tetap' },
  { value: 'every_45m', label: 'Setiap 45 Menit', sub: 'Jeda waktu tetap' },
  { value: 'every_1h', label: 'Setiap 1 Jam', sub: 'Jeda waktu tetap' },
  { value: 'every_2h', label: 'Setiap 2 Jam', sub: 'Jeda waktu tetap' },
]
const toneOptions = [
  { value: 'Edukasi & Insight Kasual', label: 'Educational & Insight' },
  { value: 'Storytelling & Pengalaman', label: 'Storytelling' },
  { value: 'Tegas, Singkat & Contrarian', label: 'Contrarian / Tajam' },
  { value: 'Diskusi & Pertanyaan Interaktif', label: 'Interaktif / Tanya' },
]
const formatOptions = [
  { value: 'auto', label: 'Otomatis', sub: 'Campur single & stack' },
  { value: 'single', label: 'Single Post', sub: '1 post ringkas (<450)' },
  { value: 'thread', label: 'Utasan Stack', sub: 'Panjang 2-4 part berantai' },
]

function cleanDisplayPreview(txt: string) {
  return (txt || '')
    .replace(/\*{2,3}/g, '')
    .replace(/^\s{0,3}#{1,6}\s+/gm, '')
    .trim()
}

const bulkForm = reactive({
  topic: '',
  count: 10,
  post_format: 'auto',
  schedule_mode: 'daily_15',
  tone: 'Edukasi & Insight Kasual',
  provider: 'gemini',
  model_name: '',
})

const maxBulk = ref(10)
const lastUsedTokens = ref(0)
const isGenerating = ref(false)
const runningJob = ref<any>(null)
const previewPosts = ref<Array<{ text: string; scheduled_for: string }>>([])
const bulkModels = ref<string[]>([])

const selectedScheduleLabel = computed(() => {
  const found = scheduleOptions.find((o) => o.value === bulkForm.schedule_mode)
  return found ? `${found.label} (${found.sub})` : bulkForm.schedule_mode
})

const selectedToneLabel = computed(() => {
  const found = toneOptions.find((t) => t.value === bulkForm.tone)
  return found ? found.label : bulkForm.tone
})

function selectBulkCount(preset: number) {
  if (preset > maxBulk.value) {
    banner.type = 'error'
    banner.text = `Batas maksimal paket saat ini adalah ${maxBulk.value} post.`
    return
  }
  banner.text = ''
  bulkForm.count = preset
}

const BULK_PREF_CACHE_PREFIX = 'ixiera_bulk_pref_v1_'
const MODELS_CACHE_PREFIX = 'ixiera_models_cache_v1_'

function persistBulkPrefs() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    localStorage.setItem(
      `${BULK_PREF_CACHE_PREFIX}${accId}`,
      JSON.stringify({
        provider: bulkForm.provider,
        model_name: bulkForm.model_name,
        schedule_mode: bulkForm.schedule_mode,
        tone: bulkForm.tone,
        max_bulk: maxBulk.value,
      })
    )
  } catch {}
}

watch(
  () => [bulkForm.provider, bulkForm.model_name, bulkForm.schedule_mode, bulkForm.tone],
  () => persistBulkPrefs()
)

async function loadModels(prov: string) {
  const base = [...(DEFAULT_MODELS_BY_PROVIDER[prov] || [])]
  if (bulkForm.model_name && bulkForm.provider === prov && !base.includes(bulkForm.model_name)) {
    base.unshift(bulkForm.model_name)
  }
  bulkModels.value = base

  const cacheKey = `${MODELS_CACHE_PREFIX}${prov}`
  try {
    const cachedRaw = localStorage.getItem(cacheKey)
    if (cachedRaw) {
      const cachedList = JSON.parse(cachedRaw)
      if (Array.isArray(cachedList) && cachedList.length > 0) {
        bulkModels.value = Array.from(new Set<string>([...base, ...cachedList]))
      }
    }
  } catch {}

  const fresh = await fetchMergedModels(prov, accountStore.activeAccountId)
  const merged = new Set<string>([
    ...(bulkForm.model_name && bulkForm.provider === prov ? [bulkForm.model_name] : []),
    ...fresh,
  ])
  bulkModels.value = Array.from(merged)
  try {
    localStorage.setItem(cacheKey, JSON.stringify(bulkModels.value))
  } catch {}
}

async function selectProvider(prov: string, _target: 'bulk' | 'config') {
  bulkForm.provider = prov
  bulkForm.model_name = ''
  openDropdown.value = null
  persistBulkPrefs()
  await loadModels(prov)
}

async function loadConfig() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  let hasSavedPref = false
  try {
    const cachedRaw = localStorage.getItem(`${BULK_PREF_CACHE_PREFIX}${accId}`)
    if (cachedRaw) {
      const pref = JSON.parse(cachedRaw)
      if (pref.provider) {
        bulkForm.provider = pref.provider
        hasSavedPref = true
      }
      if (typeof pref.model_name === 'string') {
        bulkForm.model_name = pref.model_name
        hasSavedPref = true
      }
      if (pref.schedule_mode) bulkForm.schedule_mode = pref.schedule_mode
      if (pref.tone) bulkForm.tone = pref.tone
      if (pref.max_bulk) maxBulk.value = Number(pref.max_bulk)
      await loadModels(bulkForm.provider)
    }
  } catch {}

  try {
    const res = await fetch(`${API_BASE}/config/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    if (data.max_bulk) maxBulk.value = Number(data.max_bulk)
    if (!hasSavedPref) {
      const serverProv = data.config?.provider || data.config?.ai_provider
      if (serverProv) bulkForm.provider = serverProv
      if (data.config?.model_name) bulkForm.model_name = data.config.model_name
      await loadModels(bulkForm.provider)
    }
    persistBulkPrefs()
  } catch {}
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
        topic: bulkForm.topic.trim(),
        count: bulkForm.count,
        schedule_mode: bulkForm.schedule_mode,
        tone: bulkForm.tone,
        post_format: bulkForm.post_format,
        provider: bulkForm.provider,
        model_name: bulkForm.model_name || undefined,
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      banner.type = 'error'
      banner.text = data.detail || 'Gagal menjadwalkan bulk post.'
      return
    }
    if (Array.isArray(data.posts)) previewPosts.value = data.posts
    if (typeof data.tokens_used === 'number') lastUsedTokens.value = data.tokens_used
    if (data.job) runningJob.value = data.job
    banner.type = 'info'
    banner.text = data.message || `Berhasil menjadwalkan ${bulkForm.count} post.`
  } catch (e: any) {
    banner.type = 'error'
    banner.text = e.message || 'Terjadi kesalahan saat generate.'
  } finally {
    isGenerating.value = false
  }
}

onMounted(async () => {
  await loadModels(bulkForm.provider)
  await loadConfig()
})
watch(() => accountStore.activeAccountId, loadConfig)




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

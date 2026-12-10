<template>
  <div class="w-full space-y-5 pb-12">
    <!-- HEADER -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl font-bold tracking-tight">Visual Studio</h1>
          <span class="text-[10px] font-mono px-2 py-0.5 rounded border theme-border theme-bg-sec theme-text-muted">
            {{ studioMode === 'video' ? 'BUSINESS REELS 9:16' : '2X RETINA HD' }}
          </span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          {{ studioMode === 'video'
            ? 'Gabungkan utasan stack dengan business B-roll footage & musik ambient untuk Reels / TikTok.'
            : '6 gaya desain editorial, sinkron antrean terjadwal & utasan stack.' }}
        </p>
      </div>

      <!-- ACTION BUTTONS -->
      <div class="flex flex-wrap items-center gap-2">
        <template v-if="studioMode === 'poster'">
          <Button variant="primary" size="sm" type="button" @click="attachPosterToComposer" :loading="isPosterRendering">
            <Sparkles class="w-3.5 h-3.5 mr-1.5" />
            {{ isPosterRendering ? 'Merender...' : 'Lampirkan ke Composer' }}
          </Button>
          <Button variant="secondary" size="sm" type="button" @click="exportSinglePNG" :disabled="isPosterRendering">
            <Download class="w-3.5 h-3.5 mr-1.5" />
            Download PNG
          </Button>
          <Button v-if="slides.length > 1" variant="secondary" size="sm" type="button" @click="exportAllPNGs" :disabled="isPosterRendering">
            Export Semua ({{ slides.length }})
          </Button>
        </template>

        <template v-else>
          <Button variant="primary" size="sm" type="button" @click="attachVideoToComposer" :loading="isVideoBusy">
            <Film class="w-3.5 h-3.5 mr-1.5" />
            {{ isVideoBusy ? 'Merender...' : 'Render & Lampirkan Video' }}
          </Button>
          <Button variant="secondary" size="sm" type="button" @click="downloadReelVideo" :disabled="isVideoBusy">
            <Download class="w-3.5 h-3.5 mr-1.5" />
            Download Video
          </Button>
        </template>
      </div>
    </div>

    <!-- MODE SWITCHER -->
    <div class="card p-2.5 flex flex-wrap items-center justify-between gap-3">
      <div class="inline-flex rounded-xl p-1 border theme-border theme-bg-sec">
        <button
          type="button"
          @click="studioMode = 'poster'"
          class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5"
          :class="studioMode === 'poster' ? 'bg-[var(--text)] text-[var(--bg)] shadow-sm' : 'theme-text-muted'"
        >
          <ImageIcon class="w-3.5 h-3.5" />
          <span>Poster PNG</span>
        </button>
        <button
          type="button"
          @click="switchToVideoMode"
          class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5"
          :class="studioMode === 'video' ? 'bg-[var(--text)] text-[var(--bg)] shadow-sm' : 'theme-text-muted'"
        >
          <Video class="w-3.5 h-3.5" />
          <span>Reels / TikTok Footage</span>
        </button>
      </div>

      <div class="flex items-center gap-2 text-[11px] font-mono theme-text-muted">
        <span>{{ slides.length }} Slide</span>
        <span>•</span>
        <span>Est. {{ (slides.length * secondsPerSlide).toFixed(0) }}s</span>
      </div>
    </div>

    <!-- ANTREAN TERJADWAL PICKER -->
    <div class="card p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
      <div class="flex items-center gap-2 shrink-0">
        <span class="w-2 h-2 rounded-full" :class="threadStacks.length > 0 ? 'bg-emerald-500' : 'bg-zinc-500'"></span>
        <span class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">
          Antrean Terjadwal ({{ threadStacks.length }}):
        </span>
      </div>
      <div v-if="threadStacks.length > 0" class="flex items-center gap-2 flex-1 min-w-0">
        <select v-model="selectedStackIndex" @change="loadFromStackSelection" class="input text-xs flex-1 min-w-0">
          <option v-for="(stack, idx) in threadStacks" :key="stack.id" :value="idx">
            {{ stack.parts.length > 1 ? `[Utasan Stack • ${stack.parts.length} Part]` : '[Single]' }}
            {{ formatShortDate(stack.scheduled_for) }} —
            {{ smartTruncate(stack.parts[0], 68) }}
          </option>
        </select>
      </div>
      <span v-else class="text-xs theme-text-muted">Belum ada antrean terjadwal aktif.</span>
    </div>

    <!-- KONTROL KHUSUS POSTER PNG -->
    <template v-if="studioMode === 'poster'">
      <div class="card p-3 space-y-3">
        <div class="flex items-center justify-between">
          <span class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">Gaya Desain (6 Template)</span>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] theme-text-muted mr-1">Aksen:</span>
            <button
              v-for="acc in accentPresets"
              :key="acc.id"
              type="button"
              @click="currentAccent = acc.id"
              :title="acc.label"
              class="w-4 h-4 rounded-full border transition-transform"
              :class="currentAccent === acc.id ? 'scale-125 ring-2 ring-offset-1 ring-zinc-400' : 'opacity-70 hover:opacity-100'"
              :style="{ backgroundColor: acc.swatch, borderColor: 'rgba(255,255,255,0.3)' }"
            ></button>
          </div>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
          <button
            v-for="tpl in designTemplates"
            :key="tpl.id"
            type="button"
            @click="currentLayout = tpl.id"
            class="p-2.5 rounded-xl border text-left transition flex flex-col justify-between gap-1"
            :class="currentLayout === tpl.id
              ? 'bg-[var(--text)] text-[var(--bg)] border-transparent shadow-sm'
              : 'theme-bg-sec theme-border hover:border-[var(--border-strong)]'"
          >
            <span class="text-[10px] font-mono opacity-60">{{ tpl.code }}</span>
            <span class="text-xs font-bold leading-tight">{{ tpl.name }}</span>
            <span class="text-[10px] opacity-75 leading-tight">{{ tpl.tag }}</span>
          </button>
        </div>
      </div>

      <div class="card p-3 flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-2">
          <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
            <button type="button" @click="currentFormat = 'story'" class="px-2.5 py-1 rounded text-xs font-semibold transition" :class="currentFormat === 'story' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'">Story 9:16</button>
            <button type="button" @click="currentFormat = 'feed'" class="px-2.5 py-1 rounded text-xs font-semibold transition" :class="currentFormat === 'feed' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'">Feed 4:5</button>
          </div>

          <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
            <button type="button" @click="currentTheme = 'light'" class="px-2.5 py-1 rounded text-xs font-semibold transition" :class="currentTheme === 'light' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'">Light</button>
            <button type="button" @click="currentTheme = 'dark'" class="px-2.5 py-1 rounded text-xs font-semibold transition" :class="currentTheme === 'dark' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'">Dark</button>
          </div>

          <button type="button" @click="autoHighlight = !autoHighlight" class="px-2.5 py-1.5 rounded-lg border text-xs font-semibold transition flex items-center gap-1.5" :class="autoHighlight ? 'bg-amber-500/15 border-amber-500/50 text-amber-400' : 'theme-border theme-text-muted'">
            <Highlighter class="w-3.5 h-3.5" />
            <span>Highlight: {{ autoHighlight ? 'ON' : 'OFF' }}</span>
          </button>

          <button type="button" @click="showSafeZone = !showSafeZone" class="px-2.5 py-1.5 rounded-lg border text-xs font-semibold transition flex items-center gap-1.5" :class="showSafeZone ? 'bg-sky-500/15 border-sky-500/50 text-sky-400' : 'theme-border theme-text-muted'">
            <ScanLine class="w-3.5 h-3.5" />
            <span>Safe-Zone: {{ showSafeZone ? 'ON' : 'OFF' }}</span>
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button type="button" @click="autoSplitToCarousel" class="px-2.5 py-1.5 rounded-lg border theme-border text-xs font-semibold theme-text-muted hover:theme-text transition flex items-center gap-1.5">
            <Scissors class="w-3.5 h-3.5" />
            <span>Auto-Pecah Slide</span>
          </button>

          <label class="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border theme-border text-xs font-medium cursor-pointer hover:theme-bg-hover transition">
            <ImagePlus class="w-3.5 h-3.5" />
            <span>Sisipkan Foto</span>
            <input type="file" accept="image/*" class="hidden" @change="handleCustomImage" />
          </label>

          <button v-if="customImages[currentIndex]" type="button" @click="delete customImages[currentIndex]" class="text-xs underline theme-text-muted hover:theme-text">
            Hapus Foto
          </button>
        </div>
      </div>
    </template>

    <!-- SLIDE TABS -->
    <div class="flex items-center gap-2 overflow-x-auto pb-1">
      <button
        v-for="(_, idx) in slides"
        :key="idx"
        type="button"
        @click="currentIndex = idx"
        class="px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap border transition"
        :class="currentIndex === idx ? 'bg-[var(--text)] text-[var(--bg)] border-transparent' : 'theme-bg-sec theme-border theme-text-muted'"
      >
        Part {{ String(idx + 1).padStart(2, '0') }} {{ idx === 0 ? '(Hook)' : '' }}
      </button>
      <button type="button" @click="addSlide" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border theme-border theme-text-muted hover:theme-text whitespace-nowrap">+ Part</button>
      <button v-if="slides.length > 1" type="button" @click="removeCurrentSlide" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border theme-border text-rose-400 hover:bg-rose-500/10 whitespace-nowrap">Hapus Part</button>
    </div>

    <!-- STAGE RENDERER -->
    <StudioReelPreview
      v-if="studioMode === 'video'"
      ref="reelPreviewRef"
      :slides="slides"
      :current-index="currentIndex"
      v-model:seconds-per-slide="secondsPerSlide"
      :theme="currentTheme"
      :accent="currentAccent"
      :preview-scale="previewScale"
      :display-handle="displayHandle"
      :display-name="displayName"
      :avatar-data-url="avatarDataUrl"
    />

    <StudioPosterArtboard
      v-else
      ref="posterArtboardRef"
      :slides="slides"
      :current-index="currentIndex"
      :format="currentFormat"
      :theme="currentTheme"
      :layout="currentLayout"
      :accent="currentAccent"
      :auto-highlight="autoHighlight"
      :show-safe-zone="showSafeZone"
      :is-rendering="isPosterRendering"
      :preview-scale="previewScale"
      v-model:display-handle="displayHandle"
      :display-name="displayName"
      :avatar-data-url="avatarDataUrl"
      :custom-image="customImages[currentIndex]"
      @update:slide="onUpdateSlide"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { toPng, toBlob } from 'html-to-image'
import { Sparkles, Download, ImagePlus, Highlighter, ScanLine, Scissors, Image as ImageIcon, Video, Film } from 'lucide-vue-next'
import Button from '../../components/ui/Button.vue'
import StudioPosterArtboard from '../../components/studio/StudioPosterArtboard.vue'
import StudioReelPreview from '../../components/studio/StudioReelPreview.vue'
import { useComposerStore } from '../../stores/composer'
import { useAccountStore } from '../../stores/accounts'
import { supabase } from '../../lib/supabase'
import type {
  SlideItem, ThreadStack, StudioLayoutId, StudioAccentId,
  StudioThemeMode, StudioFormatMode, DesignTemplateOption, AccentPresetOption
} from '../../types/studio'
import { parseTextToSlide, smartTruncate, formatShortDate, imageUrlToDataUrl, buildThreadStacks } from '../../utils/studioText'

const router = useRouter()
const composerStore = useComposerStore()
const accountStore = useAccountStore()

const studioMode = ref<'poster' | 'video'>('poster')
const posterArtboardRef = ref<InstanceType<typeof StudioPosterArtboard> | null>(null)
const reelPreviewRef = ref<InstanceType<typeof StudioReelPreview> | null>(null)

const currentIndex = ref(0)
const currentFormat = ref<StudioFormatMode>('story')
const currentTheme = ref<StudioThemeMode>('light')
const currentLayout = ref<StudioLayoutId>('editorial')
const currentAccent = ref<StudioAccentId>('mono')
const autoHighlight = ref(true)
const showSafeZone = ref(false)
const isPosterRendering = ref(false)
const isVideoBusy = ref(false)
const secondsPerSlide = ref(4)
const previewScale = ref(0.36)

const displayHandle = ref('@ixiera.id')
const displayName = ref('')
const avatarDataUrl = ref('')
const customImages = reactive<Record<number, string>>({})

const threadStacks = ref<ThreadStack[]>([])
const selectedStackIndex = ref(0)

const designTemplates: DesignTemplateOption[] = [
  { id: 'editorial', code: '01', name: 'Swiss Editorial', tag: 'Serif + Dual Cards' },
  { id: 'thread', code: '02', name: 'Threads Card', tag: 'UI Utasan Asli' },
  { id: 'brutalist', code: '03', name: 'Kinetic Bold', tag: 'Poster Kontras' },
  { id: 'aurora', code: '04', name: 'Aurora Glass', tag: 'Modern Frosted' },
  { id: 'terminal', code: '05', name: 'Blueprint Spec', tag: 'Struktur & Kode' },
  { id: 'magazine', code: '06', name: 'Monograph', tag: 'Kolom Majalah' }
]

const accentPresets: AccentPresetOption[] = [
  { id: 'mono', label: 'Monochrome', swatch: '#18181b', hex: '#141414' },
  { id: 'emerald', label: 'Emerald', swatch: '#10b981', hex: '#10b981' },
  { id: 'amber', label: 'Amber Gold', swatch: '#f59e0b', hex: '#f59e0b' },
  { id: 'cobalt', label: 'Cobalt Blue', swatch: '#3b82f6', hex: '#3b82f6' },
  { id: 'crimson', label: 'Crimson', swatch: '#ef4444', hex: '#ef4444' }
]

const slides = ref<SlideItem[]>([
  parseTextToSlide('Masukin Threads usahamu.\n\nPostingan dan utasan berantai otomatis terhubung dan siap diubah jadi visual Story & Reels.')
])

const nativeHeight = computed(() => (currentFormat.value === 'feed' ? 1350 : 1920))

function updateScale() {
  const maxW = Math.min(window.innerWidth - 40, 400)
  previewScale.value = Math.max(0.24, maxW / 1080)
}

function onUpdateSlide(idx: number, updated: SlideItem) {
  slides.value[idx] = updated
}

function addSlide() {
  slides.value.push(parseTextToSlide('Poin lanjutan utasan...\n\nTulis detail atau contoh nyata di bagian ini.'))
  currentIndex.value = slides.value.length - 1
}

function removeCurrentSlide() {
  if (slides.value.length <= 1) return
  slides.value.splice(currentIndex.value, 1)
  currentIndex.value = Math.max(0, currentIndex.value - 1)
}

function autoSplitToCarousel() {
  const fullText = slides.value[currentIndex.value]?.rawText || ''
  const paragraphs = fullText.split(/\n+/).map(p => p.trim()).filter(Boolean)
  if (paragraphs.length > 1) {
    slides.value = paragraphs.map(parseTextToSlide)
    currentIndex.value = 0
    return
  }
  const sentences = fullText.match(/[^.!?]+[.!?]+/g)?.map(s => s.trim()).filter(Boolean) || []
  if (sentences.length > 1) {
    slides.value = sentences.map(parseTextToSlide)
    currentIndex.value = 0
  }
}

function switchToVideoMode() {
  studioMode.value = 'video'
  if (slides.value.length === 1 && slides.value[0].rawText.split(/\n+/).filter(Boolean).length > 1) {
    autoSplitToCarousel()
  }
}

function handleCustomImage(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (ev) => {
    if (ev.target?.result) customImages[currentIndex.value] = ev.target.result as string
  }
  reader.readAsDataURL(file)
  input.value = ''
}

async function applyStackToArtboard(stack: ThreadStack) {
  slides.value = stack.parts.map(parseTextToSlide)
  currentIndex.value = 0
  for (let i = 0; i < stack.mediaUrls.length; i++) {
    const mUrl = stack.mediaUrls[i]
    if (mUrl && !customImages[i]) {
      const dataUrl = await imageUrlToDataUrl(mUrl)
      if (dataUrl) customImages[i] = dataUrl
    }
  }
}

async function loadFromStackSelection() {
  const stack = threadStacks.value[selectedStackIndex.value]
  if (stack && stack.parts.length > 0) await applyStackToArtboard(stack)
}

async function attachPosterToComposer() {
  const el = posterArtboardRef.value?.artboardEl
  if (!el) return
  isPosterRendering.value = true
  await new Promise(r => setTimeout(r, 60))
  try {
    const blob = await toBlob(el, {
      width: 1080,
      height: nativeHeight.value,
      pixelRatio: 2,
      style: { transform: 'scale(1)', transformOrigin: 'top left', margin: '0' }
    })
    if (!blob) throw new Error('Gagal merender visual')
    const file = new File([blob], `ixiera-studio-${Date.now()}.png`, { type: 'image/png' })
    composerStore.setStudioGeneratedFile(file)
    router.push('/content/create')
  } catch (err: any) {
    alert('Gagal memproses gambar: ' + (err.message || err))
  } finally {
    isPosterRendering.value = false
  }
}

async function exportSinglePNG() {
  const el = posterArtboardRef.value?.artboardEl
  if (!el) return
  isPosterRendering.value = true
  await new Promise(r => setTimeout(r, 60))
  try {
    const dataUrl = await toPng(el, {
      width: 1080,
      height: nativeHeight.value,
      pixelRatio: 2,
      style: { transform: 'scale(1)', transformOrigin: 'top left', margin: '0' }
    })
    const link = document.createElement('a')
    link.download = `ixiera-${currentLayout.value}-part-${String(currentIndex.value + 1).padStart(2, '0')}.png`
    link.href = dataUrl
    link.click()
  } finally {
    isPosterRendering.value = false
  }
}

async function exportAllPNGs() {
  isPosterRendering.value = true
  const savedIdx = currentIndex.value
  try {
    for (let i = 0; i < slides.value.length; i++) {
      currentIndex.value = i
      await new Promise(r => setTimeout(r, 150))
      await exportSinglePNG()
    }
  } finally {
    currentIndex.value = savedIdx
    isPosterRendering.value = false
  }
}

async function downloadReelVideo() {
  if (!reelPreviewRef.value) return
  isVideoBusy.value = true
  try {
    const { blob, ext } = await reelPreviewRef.value.recordVideoBlob()
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.download = `ixiera-business-reel-${Date.now()}.${ext}`
    link.href = url
    link.click()
    setTimeout(() => URL.revokeObjectURL(url), 5000)
  } catch (err: any) {
    alert('Gagal merekam video: ' + (err.message || err))
  } finally {
    isVideoBusy.value = false
  }
}

async function attachVideoToComposer() {
  if (!reelPreviewRef.value) return
  isVideoBusy.value = true
  try {
    const { blob, ext } = await reelPreviewRef.value.recordVideoBlob()
    const file = new File([blob], `ixiera-business-reel-${Date.now()}.${ext}`, {
      type: ext === 'mp4' ? 'video/mp4' : 'video/webm'
    })
    composerStore.setStudioGeneratedFile(file)
    router.push('/content/create')
  } catch (err: any) {
    alert('Gagal merekam video: ' + (err.message || err))
  } finally {
    isVideoBusy.value = false
  }
}

onMounted(async () => {
  updateScale()
  window.addEventListener('resize', updateScale)

  let hasLoadedFromComposer = false
  if (composerStore.studioParts.length > 0) {
    slides.value = composerStore.studioParts.map(parseTextToSlide)
    currentIndex.value = 0
    hasLoadedFromComposer = true
  } else {
    const localDraft = localStorage.getItem('ixiera_draft_text')
    if (localDraft && localDraft.trim()) {
      slides.value = [parseTextToSlide(localDraft)]
      hasLoadedFromComposer = true
    }
  }

  if (composerStore.studioUsername) {
    const u = composerStore.studioUsername
    displayHandle.value = u.startsWith('@') ? u : `@${u}`
  }

  await accountStore.fetchAccounts()
  const activeAcc =
    accountStore.accounts.find((a: any) => a.id === accountStore.activeAccountId) ||
    accountStore.accounts[0]

  if (activeAcc) {
    if (!composerStore.studioUsername && activeAcc.username) {
      displayHandle.value = activeAcc.username.startsWith('@') ? activeAcc.username : `@${activeAcc.username}`
    }
    if ((activeAcc as any).name) displayName.value = (activeAcc as any).name
    if (activeAcc.profile_picture_url) {
      const picData = await imageUrlToDataUrl(activeAcc.profile_picture_url)
      if (picData) avatarDataUrl.value = picData
    }

    const { data: posts } = await supabase
      .schema('threads')
      .from('scheduled_posts')
      .select('id, text, scheduled_for, status, parent_id, sequence_number, media')
      .eq('account_id', activeAcc.id)
      .eq('status', 'scheduled')
      .order('scheduled_for', { ascending: true })
      .limit(100)

    if (posts && posts.length > 0) {
      const stacks = buildThreadStacks(posts)
      threadStacks.value = stacks
      if (!hasLoadedFromComposer && stacks.length > 0) {
        selectedStackIndex.value = 0
        await applyStackToArtboard(stacks[0])
      }
    }
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateScale)
})
</script>

<template>
  <div class="space-y-4">
    <!-- KONTROL BUSINESS FOOTAGE & SLIDE -->
    <div class="card p-3.5 space-y-3">
      <!-- Baris 1: Pilih Business B-Roll Footage -->
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="space-y-1">
          <div class="text-[10px] font-bold uppercase tracking-wider theme-text-muted flex items-center gap-1.5">
            <Clapperboard class="w-3 h-3" />
            <span>Business B-Roll Footage</span>
          </div>
          <div class="flex flex-wrap items-center gap-1.5">
            <button
              v-for="cat in BROLL_CATEGORIES"
              :key="cat.id"
              type="button"
              @click="selectBrollCategory(cat.id)"
              class="px-2.5 py-1.5 rounded-lg border text-xs font-semibold transition"
              :class="selectedBrollCat === cat.id && !customVideoName
                ? 'bg-[var(--text)] text-[var(--bg)] border-transparent'
                : 'theme-bg-sec theme-border theme-text-muted hover:theme-text'"
            >
              {{ cat.label }}
            </button>

            <button
              v-if="!customVideoName"
              type="button"
              @click="cycleBrollClip"
              class="px-2 py-1.5 rounded-lg border theme-border text-xs theme-text-muted hover:theme-text transition"
              title="Ganti clip lain dalam kategori ini"
            >
              ↻ Ganti Clip
            </button>

            <label
              class="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-xs font-semibold cursor-pointer transition"
              :class="customVideoName ? 'bg-emerald-500/15 border-emerald-500 text-emerald-400' : 'theme-border theme-text-muted hover:theme-text'"
            >
              <Upload class="w-3 h-3" />
              <span>{{ customVideoName ? smartTruncate(customVideoName, 18) : 'Upload Video Sendiri' }}</span>
              <input type="file" accept="video/*" class="hidden" @change="handleCustomVideoUpload" />
            </label>
          </div>
        </div>

        <!-- Gaya Layout Overlay & Durasi Slide -->
        <div class="flex flex-wrap items-center gap-2">
          <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
            <button
              type="button"
              @click="videoStyle = 'broll_editorial'"
              class="px-2.5 py-1 rounded text-xs font-semibold transition"
              :class="videoStyle === 'broll_editorial' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
            >
              Editorial Footage
            </button>
            <button
              type="button"
              @click="videoStyle = 'broll_card'"
              class="px-2.5 py-1 rounded text-xs font-semibold transition"
              :class="videoStyle === 'broll_card' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
            >
              Glass Card
            </button>
            <button
              type="button"
              @click="videoStyle = 'minimal_dark'"
              class="px-2.5 py-1 rounded text-xs font-semibold transition"
              :class="videoStyle === 'minimal_dark' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
            >
              Clean Slide
            </button>
          </div>

          <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
            <button
              v-for="sec in [3, 4, 5]"
              :key="sec"
              type="button"
              @click="$emit('update:secondsPerSlide', sec)"
              class="px-2 py-1 rounded text-xs font-semibold transition"
              :class="secondsPerSlide === sec ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
            >
              {{ sec }}s/slide
            </button>
          </div>
        </div>
      </div>

      <!-- Baris 2: Musik Ambient & Gelap Overlay -->
      <div class="flex flex-wrap items-center justify-between gap-3 pt-2 border-t theme-border">
        <div class="flex flex-wrap items-center gap-1.5">
          <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted flex items-center gap-1 mr-1">
            <Music class="w-3 h-3" /> Audio:
          </span>
          <button
            v-for="m in audioOptions"
            :key="m.id"
            type="button"
            @click="selectedAudio = m.id"
            class="px-2.5 py-1 rounded-lg border text-xs font-semibold transition"
            :class="selectedAudio === m.id ? 'bg-[var(--text)] text-[var(--bg)] border-transparent' : 'theme-bg-sec theme-border theme-text-muted'"
          >
            {{ m.label }}
          </button>

          <label
            class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs font-semibold cursor-pointer transition"
            :class="selectedAudio === 'custom' ? 'bg-emerald-500/15 border-emerald-500 text-emerald-400' : 'theme-border theme-text-muted'"
          >
            <Upload class="w-3 h-3" />
            <span>{{ customAudioName ? smartTruncate(customAudioName, 16) : 'Upload MP3' }}</span>
            <input type="file" accept="audio/*" class="hidden" @change="handleCustomAudioUpload" />
          </label>
        </div>

        <div class="flex items-center gap-2 text-xs theme-text-muted">
          <span>Kontras Gelap:</span>
          <input
            type="range"
            min="0.35"
            max="0.85"
            step="0.05"
            v-model.number="dimStrength"
            class="w-24 accent-current"
          />
        </div>
      </div>
    </div>

    <!-- STAGE VIDEO CANVAS -->
    <div class="flex flex-col items-center justify-center py-2 space-y-3">
      <div class="flex items-center gap-3">
        <button
          type="button"
          @click="togglePreviewPlay"
          class="px-4 py-1.5 rounded-full text-xs font-bold border theme-border theme-bg-sec hover:theme-bg-hover transition flex items-center gap-1.5"
        >
          <component :is="isPreviewPlaying ? Pause : Play" class="w-3.5 h-3.5" />
          <span>{{ isPreviewPlaying ? 'Pause Preview' : 'Play Preview Footage + Audio' }}</span>
        </button>
        <span v-if="isBrollLoading" class="text-[11px] font-mono text-amber-400">Memuat footage...</span>
        <span v-else class="text-[11px] font-mono theme-text-muted">1080 × 1920 PX • 9:16 REELS / TIKTOK</span>
      </div>

      <div v-if="isRendering" class="w-full max-w-[360px] space-y-1">
        <div class="w-full h-2 rounded-full overflow-hidden theme-bg-sec border theme-border">
          <div class="h-full bg-emerald-500 transition-all duration-150" :style="{ width: `${renderProgress}%` }"></div>
        </div>
        <p class="text-[11px] text-center font-mono theme-text-muted">
          Merekam video &amp; audio... {{ renderProgress }}%
        </p>
      </div>

      <div
        class="relative shadow-2xl rounded-2xl overflow-hidden border theme-border bg-black"
        :style="{ width: `${Math.round(1080 * previewScale)}px`, height: `${Math.round(1920 * previewScale)}px` }"
      >
        <canvas ref="canvasRef" width="1080" height="1920" class="w-full h-full block"></canvas>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { Clapperboard, Music, Upload, Play, Pause } from 'lucide-vue-next'
import type { SlideItem, StudioAccentId, StudioThemeMode } from '../../types/studio'
import { smartTruncate } from '../../utils/studioText'
import { BROLL_CATEGORIES, resolveBrollVideoUrl, loadCorsSafeVideoElement } from '../../utils/studioBroll'
import { drawBusinessReelFrame, scheduleAmbientAudio } from '../../utils/studioVideoEngine'

const props = defineProps<{
  slides: SlideItem[]
  currentIndex: number
  secondsPerSlide: number
  theme: StudioThemeMode
  accent: StudioAccentId
  previewScale: number
  displayHandle: string
  displayName: string
  avatarDataUrl: string
}>()

defineEmits<{
  (e: 'update:secondsPerSlide', val: number): void
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)
const selectedBrollCat = ref('workspace')
const brollVariant = ref(0)
const videoStyle = ref<'broll_editorial' | 'broll_card' | 'minimal_dark'>('broll_editorial')
const selectedAudio = ref<'ambient_piano' | 'warm_pad' | 'none' | 'custom'>('ambient_piano')
const dimStrength = ref(0.58)

const isBrollLoading = ref(false)
const isPreviewPlaying = ref(false)
const isRendering = ref(false)
const renderProgress = ref(0)

const customVideoName = ref('')
const customAudioName = ref('')
const customAudioBuffer = ref<AudioBuffer | null>(null)

let brollVideoEl: HTMLVideoElement | null = null
let avatarImgEl: HTMLImageElement | null = null
let rafId: number | null = null
let previewStartMs = 0
let audioCtx: AudioContext | null = null

const audioOptions = [
  { id: 'ambient_piano' as const, label: 'Ambient Piano' },
  { id: 'warm_pad' as const, label: 'Warm Pad' },
  { id: 'none' as const, label: 'Tanpa Musik' }
]

function renderAtTime(sec: number) {
  const ctx = canvasRef.value?.getContext('2d')
  if (!ctx) return
  drawBusinessReelFrame({
    ctx,
    elapsedSec: sec,
    slides: props.slides,
    secondsPerSlide: props.secondsPerSlide,
    theme: props.theme,
    accent: props.accent,
    videoStyle: videoStyle.value,
    displayHandle: props.displayHandle,
    displayName: props.displayName,
    avatarImg: avatarImgEl,
    brollVideo: brollVideoEl,
    dimStrength: dimStrength.value
  })
}

async function loadSelectedBroll() {
  isBrollLoading.value = true
  try {
    const url = await resolveBrollVideoUrl(selectedBrollCat.value, brollVariant.value)
    const vid = await loadCorsSafeVideoElement(url)
    if (vid) {
      brollVideoEl = vid
      vid.currentTime = 0.5
      await new Promise(r => setTimeout(r, 80))
    }
  } finally {
    isBrollLoading.value = false
    if (!isPreviewPlaying.value) {
      renderAtTime(props.currentIndex * props.secondsPerSlide + 0.5)
    }
  }
}

async function selectBrollCategory(catId: string) {
  customVideoName.value = ''
  selectedBrollCat.value = catId
  brollVariant.value = 0
  await loadSelectedBroll()
}

async function cycleBrollClip() {
  brollVariant.value += 1
  await loadSelectedBroll()
}

async function handleCustomVideoUpload(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  isBrollLoading.value = true
  try {
    const objUrl = URL.createObjectURL(file)
    const vid = await loadCorsSafeVideoElement(objUrl)
    if (vid) {
      brollVideoEl = vid
      customVideoName.value = file.name
      vid.currentTime = 0.2
      await new Promise(r => setTimeout(r, 80))
      renderAtTime(props.currentIndex * props.secondsPerSlide + 0.5)
    }
  } finally {
    isBrollLoading.value = false
    input.value = ''
  }
}

async function handleCustomAudioUpload(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  try {
    const buf = await file.arrayBuffer()
    const ctx = new AudioContext()
    customAudioBuffer.value = await ctx.decodeAudioData(buf)
    customAudioName.value = file.name
    selectedAudio.value = 'custom'
    await ctx.close()
  } catch {
    alert('Format audio tidak didukung. Gunakan MP3, WAV, atau M4A.')
  } finally {
    input.value = ''
  }
}

function stopPreview() {
  isPreviewPlaying.value = false
  if (rafId !== null) {
    cancelAnimationFrame(rafId)
    rafId = null
  }
  if (brollVideoEl) {
    brollVideoEl.pause()
  }
  if (audioCtx) {
    audioCtx.close().catch(() => {})
    audioCtx = null
  }
}

async function togglePreviewPlay() {
  if (isPreviewPlaying.value) {
    stopPreview()
    return
  }

  isPreviewPlaying.value = true
  const totalDur = props.slides.length * props.secondsPerSlide
  previewStartMs = performance.now()

  if (brollVideoEl) {
    brollVideoEl.currentTime = 0
    brollVideoEl.play().catch(() => {})
  }

  if (selectedAudio.value !== 'none') {
    audioCtx = new AudioContext()
    scheduleAmbientAudio(audioCtx, audioCtx.destination, totalDur, selectedAudio.value, customAudioBuffer.value)
  }

  const loop = (now: number) => {
    if (!isPreviewPlaying.value) return
    const elapsed = (now - previewStartMs) / 1000
    if (elapsed >= totalDur) {
      stopPreview()
      renderAtTime(0.5)
      return
    }
    renderAtTime(elapsed)
    rafId = requestAnimationFrame(loop)
  }
  rafId = requestAnimationFrame(loop)
}

async function recordVideoBlob(): Promise<{ blob: Blob; ext: string }> {
  const canvas = canvasRef.value
  if (!canvas) throw new Error('Canvas belum siap')

  stopPreview()
  isRendering.value = true
  renderProgress.value = 0

  const totalDur = props.slides.length * props.secondsPerSlide
  const stream = canvas.captureStream(30)

  let recAudioCtx: AudioContext | null = null
  if (selectedAudio.value !== 'none') {
    recAudioCtx = new AudioContext()
    const dest = recAudioCtx.createMediaStreamDestination()
    scheduleAmbientAudio(recAudioCtx, dest, totalDur, selectedAudio.value, customAudioBuffer.value)
    for (const t of dest.stream.getAudioTracks()) {
      stream.addTrack(t)
    }
  }

  if (brollVideoEl) {
    brollVideoEl.currentTime = 0
    await brollVideoEl.play().catch(() => {})
  }

  const candidates = [
    { mime: 'video/mp4;codecs=avc1,mp4a.40.2', ext: 'mp4' },
    { mime: 'video/mp4', ext: 'mp4' },
    { mime: 'video/webm;codecs=vp9,opus', ext: 'webm' },
    { mime: 'video/webm', ext: 'webm' }
  ]
  const chosen = candidates.find(c => typeof MediaRecorder !== 'undefined' && MediaRecorder.isTypeSupported(c.mime)) || {
    mime: '',
    ext: 'webm'
  }

  const chunks: BlobPart[] = []
  const recorder = chosen.mime
    ? new MediaRecorder(stream, { mimeType: chosen.mime, videoBitsPerSecond: 6_000_000 })
    : new MediaRecorder(stream)

  recorder.ondataavailable = (e) => {
    if (e.data && e.data.size > 0) chunks.push(e.data)
  }

  const done = new Promise<void>(resolve => {
    recorder.onstop = () => resolve()
  })

  recorder.start(200)
  const startMs = performance.now()

  await new Promise<void>(resolve => {
    const tick = (now: number) => {
      const elapsed = (now - startMs) / 1000
      renderProgress.value = Math.min(99, Math.round((elapsed / totalDur) * 100))
      if (elapsed >= totalDur) {
        renderAtTime(totalDur - 0.02)
        resolve()
        return
      }
      renderAtTime(elapsed)
      requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  })

  recorder.stop()
  await done
  renderProgress.value = 100

  if (brollVideoEl) brollVideoEl.pause()
  if (recAudioCtx) await recAudioCtx.close().catch(() => {})
  isRendering.value = false

  return {
    blob: new Blob(chunks, { type: chosen.mime || 'video/webm' }),
    ext: chosen.ext
  }
}

defineExpose({ recordVideoBlob, isRendering, renderProgress })

watch(
  () => [props.currentIndex, props.theme, props.accent, videoStyle.value, dimStrength.value],
  () => {
    if (!isPreviewPlaying.value) {
      renderAtTime(props.currentIndex * props.secondsPerSlide + 0.5)
    }
  }
)

watch(
  () => props.avatarDataUrl,
  (val) => {
    if (!val) {
      avatarImgEl = null
      return
    }
    const img = new Image()
    img.onload = () => {
      avatarImgEl = img
      if (!isPreviewPlaying.value) renderAtTime(props.currentIndex * props.secondsPerSlide + 0.5)
    }
    img.src = val
  },
  { immediate: true }
)

onMounted(async () => {
  await loadSelectedBroll()
})

onBeforeUnmount(() => {
  stopPreview()
})
</script>

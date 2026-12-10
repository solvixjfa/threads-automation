<template>
  <div class="w-full space-y-5 pb-12">
    <!-- HEADER -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl font-bold tracking-tight">Visual Studio</h1>
          <span class="text-[10px] font-mono px-2 py-0.5 rounded border theme-border theme-bg-sec theme-text-muted">2X RETINA HD</span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          Ubah teks &amp; utasan stack berantai jadi visual siap tayang ke Threads &amp; IG Story. Klik teks di poster untuk edit langsung.
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <Button
          variant="primary"
          size="sm"
          type="button"
          @click="attachToComposer"
          :loading="isRendering"
        >
          <Sparkles class="w-3.5 h-3.5 mr-1.5" />
          {{ isRendering ? 'Merender...' : 'Lampirkan ke Composer' }}
        </Button>
        <Button
          variant="secondary"
          size="sm"
          type="button"
          @click="exportSinglePNG"
          :disabled="isRendering"
        >
          <Download class="w-3.5 h-3.5 mr-1.5" />
          Download PNG
        </Button>
        <Button
          v-if="slides.length > 1"
          variant="secondary"
          size="sm"
          type="button"
          @click="exportAllPNGs"
          :disabled="isRendering"
        >
          Export Semua ({{ slides.length }})
        </Button>
      </div>
    </div>

    <!-- SOURCE PICKER (Auto-terhubung ke Antrean & Utasan Stack Berantai) -->
    <div v-if="threadStacks.length > 0" class="card p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
      <div class="flex items-center gap-2 shrink-0">
        <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
        <span class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">
          Terhubung ke Antrean ({{ threadStacks.length }}):
        </span>
      </div>
      <div class="flex items-center gap-2 flex-1 min-w-0">
        <select v-model="selectedStackIndex" @change="loadFromStackSelection" class="input text-xs flex-1 min-w-0">
          <option v-for="(stack, idx) in threadStacks" :key="stack.id" :value="idx">
            {{ stack.parts.length > 1 ? `[Utasan Stack • ${stack.parts.length} Part]` : '[Single]' }}
            {{ stack.parts[0].slice(0, 72) }}{{ stack.parts[0].length > 72 ? '...' : '' }}
          </option>
        </select>
      </div>
    </div>

    <!-- TOOLBAR KONTROL -->
    <div class="card p-3 flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2">
        <!-- Format -->
        <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
          <button
            type="button"
            @click="currentFormat = 'story'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentFormat === 'story' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Story 9:16
          </button>
          <button
            type="button"
            @click="currentFormat = 'feed'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentFormat === 'feed' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Feed 4:5
          </button>
        </div>

        <!-- Theme -->
        <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
          <button
            type="button"
            @click="currentTheme = 'light'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentTheme === 'light' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Paper Light
          </button>
          <button
            type="button"
            @click="currentTheme = 'dark'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentTheme === 'dark' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Obsidian Dark
          </button>
        </div>

        <!-- Layout Preset -->
        <div class="inline-flex rounded-lg p-1 border theme-border theme-bg-sec">
          <button
            type="button"
            @click="currentLayout = 'editorial'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentLayout === 'editorial' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Editorial Stack
          </button>
          <button
            type="button"
            @click="currentLayout = 'thread'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentLayout === 'thread' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Utasan Card
          </button>
          <button
            type="button"
            @click="currentLayout = 'ticket'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentLayout === 'ticket' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Pass Card
          </button>
        </div>
      </div>

      <div class="flex items-center gap-2">
        <button
          type="button"
          @click="showGuides = !showGuides"
          class="px-2.5 py-1.5 rounded-lg border theme-border text-xs font-medium theme-text-muted hover:theme-text transition"
        >
          Grid: {{ showGuides ? 'ON' : 'OFF' }}
        </button>

        <label class="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border theme-border text-xs font-medium cursor-pointer hover:theme-bg-hover transition">
          <ImagePlus class="w-3.5 h-3.5" />
          <span>Sisipkan Foto</span>
          <input type="file" accept="image/*" class="hidden" @change="handleCustomImage" />
        </label>

        <button
          v-if="customImages[currentIndex]"
          type="button"
          @click="delete customImages[currentIndex]"
          class="text-xs underline theme-text-muted hover:theme-text"
        >
          Hapus Foto
        </button>
      </div>
    </div>

    <!-- SLIDE TABS (Utasan Multi-Part) -->
    <div class="flex items-center gap-2 overflow-x-auto pb-1">
      <button
        v-for="(slide, idx) in slides"
        :key="idx"
        type="button"
        @click="currentIndex = idx"
        class="px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap border transition"
        :class="currentIndex === idx ? 'bg-[var(--text)] text-[var(--bg)] border-transparent' : 'theme-bg-sec theme-border theme-text-muted'"
      >
        Part {{ String(idx + 1).padStart(2, '0') }} {{ idx === 0 ? '(Hook)' : '' }}
      </button>
      <button
        type="button"
        @click="addSlide"
        class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border theme-border theme-text-muted hover:theme-text whitespace-nowrap"
      >
        + Part
      </button>
    </div>

    <!-- STAGE ARTBOARD -->
    <div class="flex flex-col items-center justify-center py-2">
      <div class="text-[11px] font-mono theme-text-muted mb-3">
        {{ currentFormat === 'story' ? '1080 × 1920 PX (STORY 9:16 — AUTO SHARE IG STORY)' : '1080 × 1350 PX (FEED 4:5 — CAROUSEL)' }}
      </div>

      <div
        class="relative shadow-2xl rounded-xl overflow-hidden border theme-border bg-zinc-900"
        :style="{ width: `${Math.round(1080 * previewScale)}px`, height: `${Math.round(nativeHeight * previewScale)}px` }"
      >
        <div
          ref="artboardRef"
          class="studio-artboard"
          :class="[
            currentTheme === 'light' ? 'poster-light' : 'poster-dark',
            currentFormat === 'feed' ? 'format-feed' : '',
            showGuides ? 'show-guides' : ''
          ]"
          :style="{ transform: `scale(${previewScale})` }"
        >
          <div class="grid-overlay"></div>

          <!-- HEADER POSTER -->
          <header class="flex items-center justify-between pb-6 border-b relative z-10" style="border-color: var(--border-hairline);">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 rounded-xl flex items-center justify-center font-bold text-2xl" style="background-color: var(--invert-bg); color: var(--invert-fg);">
                @
              </div>
              <span
                contenteditable="true"
                @blur="onEditHandle"
                class="font-bold tracking-tight"
                style="font-size: 36px;"
              >{{ displayHandle }}</span>
            </div>
            <div
              contenteditable="true"
              class="font-tech text-xl font-semibold uppercase tracking-widest px-5 py-2 rounded-full border"
              style="border-color: var(--border-hairline); color: var(--text-secondary);"
            >
              {{ slides.length > 1 ? `UTASAN ${String(currentIndex + 1).padStart(2, '0')}/${String(slides.length).padStart(2, '0')}` : '01 / 01' }}
            </div>
          </header>

          <!-- BODY POSTER -->
          <div class="flex-1 flex flex-col justify-between relative z-10" :class="currentFormat === 'feed' ? 'my-5' : 'my-8'">
            <!-- PRESET 1: EDITORIAL STACK (Dengan Dual Tilted Cards di Bawah seperti Mockup) -->
            <template v-if="currentLayout === 'editorial'">
              <div>
                <h1
                  contenteditable="true"
                  @blur="onEditHeadline"
                  class="font-editorial tracking-tight leading-[0.98] whitespace-pre-line"
                  :style="{ fontSize: dynamicHeadlineSize }"
                >{{ currentSlide.headline }}</h1>

                <!-- Handle Pill Bar -->
                <div class="mt-7 rounded-2xl px-6 py-4 border flex items-center justify-between" style="background-color: var(--bg-card); border-color: var(--border-hairline);">
                  <span class="font-semibold" style="font-size: 28px;">{{ displayHandle }}</span>
                  <span class="font-tech text-lg font-bold px-5 py-2 rounded-xl" style="background-color: var(--invert-bg); color: var(--invert-fg);">
                    {{ slides.length > 1 ? `Utasan (${slides.length} Part)` : 'Baca Utasan' }}
                  </span>
                </div>

                <p
                  v-if="currentSlide.subtext"
                  contenteditable="true"
                  @blur="onEditSubtext"
                  class="mt-6 leading-relaxed whitespace-pre-line"
                  :style="{ fontSize: currentFormat === 'feed' ? '26px' : '30px', color: 'var(--text-secondary)' }"
                >{{ currentSlide.subtext }}</p>
              </div>

              <!-- Jika user sisipkan foto custom -->
              <div v-if="customImages[currentIndex]" class="rounded-3xl overflow-hidden border my-4" style="border-color: var(--border-strong); height: 420px;">
                <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
              </div>

              <!-- Jika tanpa foto: Dual Tilted Thread Cards (mengisi area bawah dengan preview utasan berantai) -->
              <div v-else class="grid grid-cols-2 gap-6 pt-4 pb-2 items-end">
                <div
                  class="rounded-3xl p-7 border flex flex-col justify-between shadow-xl"
                  style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong); transform: rotate(-2.2deg); min-height: 410px;"
                >
                  <div>
                    <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: rgba(128,128,128,0.28);">
                      <span class="w-8 h-8 rounded-full border flex items-center justify-center font-bold text-sm" style="border-color: rgba(128,128,128,0.5);">@</span>
                      <span class="font-tech text-xs opacity-60">{{ previewCardLeft.tag }}</span>
                    </div>
                    <div contenteditable="true" class="font-editorial leading-[1.06] whitespace-pre-line" style="font-size: 40px;">
                      {{ previewCardLeft.title }}
                    </div>
                    <p v-if="previewCardLeft.desc" contenteditable="true" class="mt-3 leading-snug opacity-75 whitespace-pre-line" style="font-size: 20px;">
                      {{ previewCardLeft.desc }}
                    </p>
                  </div>
                  <div class="pt-4 mt-4 border-t flex items-center justify-between font-tech text-xs opacity-70" style="border-color: rgba(128,128,128,0.28);">
                    <span>{{ displayHandle }}</span>
                    <span>01</span>
                  </div>
                </div>

                <div
                  class="rounded-3xl p-7 border flex flex-col justify-between shadow-xl"
                  style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong); transform: rotate(2.2deg); min-height: 410px;"
                >
                  <div>
                    <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: rgba(128,128,128,0.28);">
                      <span class="w-8 h-8 rounded-full border flex items-center justify-center font-bold text-sm" style="border-color: rgba(128,128,128,0.5);">@</span>
                      <span class="font-tech text-xs opacity-60">{{ previewCardRight.tag }}</span>
                    </div>
                    <div contenteditable="true" class="font-editorial leading-[1.06] whitespace-pre-line" style="font-size: 40px;">
                      {{ previewCardRight.title }}
                    </div>
                    <p v-if="previewCardRight.desc" contenteditable="true" class="mt-3 leading-snug opacity-75 whitespace-pre-line" style="font-size: 20px;">
                      {{ previewCardRight.desc }}
                    </p>
                  </div>
                  <div class="pt-4 mt-4 border-t flex items-center justify-between font-tech text-xs opacity-70" style="border-color: rgba(128,128,128,0.28);">
                    <span>{{ displayHandle }}</span>
                    <span>02</span>
                  </div>
                </div>
              </div>
            </template>

            <!-- PRESET 2: UTASAN CARD -->
            <template v-else-if="currentLayout === 'thread'">
              <div class="my-auto rounded-3xl p-10 border-2 space-y-7" style="background-color: var(--bg-card); border-color: var(--border-strong);">
                <div class="flex items-center justify-between pb-5 border-b" style="border-color: var(--border-hairline);">
                  <div class="flex items-center gap-4">
                    <div class="w-14 h-14 rounded-full flex items-center justify-center font-tech text-2xl font-bold" style="background-color: var(--invert-bg); color: var(--invert-fg);">
                      {{ displayHandle.replace('@', '').slice(0, 2).toUpperCase() || 'IX' }}
                    </div>
                    <div>
                      <div class="text-2xl font-bold">{{ displayHandle }}</div>
                      <div class="font-tech text-base" style="color: var(--text-muted);">THREADS SERIAL</div>
                    </div>
                  </div>
                  <span class="font-tech text-lg px-4 py-1.5 rounded-full border" style="border-color: var(--border-hairline);">
                    PART {{ currentIndex + 1 }}/{{ slides.length }}
                  </span>
                </div>

                <div
                  contenteditable="true"
                  @blur="onEditFullBody"
                  class="leading-snug whitespace-pre-line font-medium"
                  :style="{ fontSize: dynamicCardTextSize }"
                >{{ currentSlide.rawText }}</div>

                <div v-if="customImages[currentIndex]" class="rounded-2xl overflow-hidden border" style="border-color: var(--border-hairline); height: 340px;">
                  <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
                </div>

                <div class="pt-5 border-t flex items-center justify-between font-tech text-lg" style="border-color: var(--border-hairline); color: var(--text-muted);">
                  <span>{{ slides.length > 1 ? `LANJUT KE PART ${Math.min(currentIndex + 2, slides.length)} →` : 'REPOST • LIKE • REPLY' }}</span>
                  <span>{{ currentSlide.rawText.length }} CHARS</span>
                </div>
              </div>
            </template>

            <!-- PRESET 3: PASS / TICKET CARD -->
            <template v-else>
              <div class="my-auto rounded-3xl p-10 border" style="background-color: var(--bg-card); border-color: var(--border-strong);">
                <div class="font-tech text-lg uppercase tracking-widest mb-3" style="color: var(--text-muted);">
                  KEY TAKEAWAY // 0{{ currentIndex + 1 }}
                </div>
                <h2
                  contenteditable="true"
                  @blur="onEditHeadline"
                  class="font-editorial leading-tight whitespace-pre-line"
                  :style="{ fontSize: currentFormat === 'feed' ? '72px' : '86px' }"
                >{{ currentSlide.headline }}</h2>

                <div class="css-ticket-divider"></div>

                <p
                  contenteditable="true"
                  @blur="onEditSubtext"
                  class="leading-relaxed whitespace-pre-line"
                  :style="{ fontSize: currentFormat === 'feed' ? '28px' : '32px', color: 'var(--text-secondary)' }"
                >{{ currentSlide.subtext || currentSlide.rawText }}</p>

                <div v-if="customImages[currentIndex]" class="rounded-2xl overflow-hidden border mt-6" style="border-color: var(--border-hairline); height: 260px;">
                  <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
                </div>
              </div>
            </template>
          </div>

          <!-- FOOTER POSTER -->
          <footer class="pt-5 border-t flex items-center justify-between relative z-10" style="border-color: var(--border-hairline);">
            <span contenteditable="true" class="font-tech text-lg" style="color: var(--text-secondary);">
              {{ displayHandle }} • Threads Note
            </span>
            <span contenteditable="true" class="font-tech text-xl font-bold tracking-tight">
              threads.net/{{ displayHandle.replace('@', '') }}
            </span>
          </footer>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { toPng, toBlob } from 'html-to-image'
import { Sparkles, Download, ImagePlus } from 'lucide-vue-next'
import Button from '../../components/ui/Button.vue'
import { useComposerStore } from '../../stores/composer'
import { useAccountStore } from '../../stores/accounts'
import { supabase } from '../../lib/supabase'

interface SlideItem {
  rawText: string
  headline: string
  subtext: string
}

interface ThreadStack {
  id: string
  scheduled_for: string
  status: string
  parts: string[]
}

const router = useRouter()
const composerStore = useComposerStore()
const accountStore = useAccountStore()

const artboardRef = ref<HTMLElement | null>(null)
const currentIndex = ref(0)
const currentFormat = ref<'story' | 'feed'>('story')
const currentTheme = ref<'light' | 'dark'>('light')
const currentLayout = ref<'editorial' | 'thread' | 'ticket'>('editorial')
const showGuides = ref(false)
const isRendering = ref(false)
const previewScale = ref(0.36)
const displayHandle = ref('@ixiera.id')
const customImages = reactive<Record<number, string>>({})

const threadStacks = ref<ThreadStack[]>([])
const selectedStackIndex = ref(0)

function parseTextToSlide(text: string): SlideItem {
  const clean = (text || '').trim()
  const lines = clean.split('\n').map(l => l.trim()).filter(Boolean)
  if (lines.length <= 1) {
    const sentenceMatch = clean.match(/^(.+?[.!?])\s+(.+)$/s)
    if (sentenceMatch && sentenceMatch[1].length <= 115) {
      return {
        rawText: clean,
        headline: sentenceMatch[1],
        subtext: sentenceMatch[2]
      }
    }
    return {
      rawText: clean,
      headline: clean,
      subtext: ''
    }
  }
  return {
    rawText: clean,
    headline: lines[0],
    subtext: lines.slice(1).join('\n\n')
  }
}

const slides = ref<SlideItem[]>([
  parseTextToSlide(
    'Masukin Threads usahamu.\n\nPostingan dan utasan berantai otomatis terhubung dan siap diubah jadi visual Story.'
  )
])

const currentSlide = computed(() => slides.value[currentIndex.value] || slides.value[0])
const nativeHeight = computed(() => (currentFormat.value === 'feed' ? 1350 : 1920))

// Isi 2 kartu miring di bagian bawah (otomatis ambil dari Part selanjutnya di utasan stack!)
const previewCardLeft = computed(() => {
  const next1 = slides.value[currentIndex.value + 1]
  if (next1) {
    return {
      tag: `PART 0${currentIndex.value + 2}`,
      title: next1.headline.slice(0, 75),
      desc: next1.subtext.slice(0, 95)
    }
  }
  const paragraphs = currentSlide.value.subtext.split('\n').map(s => s.trim()).filter(Boolean)
  return {
    tag: 'POIN 01',
    title: (paragraphs[0] || currentSlide.value.headline).slice(0, 72),
    desc: (paragraphs[1] || 'Insight utama dari utasan ini.').slice(0, 90)
  }
})

const previewCardRight = computed(() => {
  const next2 = slides.value[currentIndex.value + 2]
  if (next2) {
    return {
      tag: `PART 0${currentIndex.value + 3}`,
      title: next2.headline.slice(0, 75),
      desc: next2.subtext.slice(0, 95)
    }
  }
  const paragraphs = currentSlide.value.subtext.split('\n').map(s => s.trim()).filter(Boolean)
  return {
    tag: 'POIN 02',
    title: (paragraphs[2] || paragraphs[1] || 'Simpan & bagikan utasan lengkapnya.').slice(0, 72),
    desc: (paragraphs[3] || `Ikuti pembahasan lengkap di ${displayHandle.value}`).slice(0, 90)
  }
})

const dynamicHeadlineSize = computed(() => {
  const len = currentSlide.value.headline.length
  const isFeed = currentFormat.value === 'feed'
  if (len <= 48) return isFeed ? '84px' : '102px'
  if (len <= 95) return isFeed ? '68px' : '82px'
  if (len <= 165) return isFeed ? '54px' : '64px'
  return isFeed ? '44px' : '52px'
})

const dynamicCardTextSize = computed(() => {
  const len = currentSlide.value.rawText.length
  if (len <= 140) return '42px'
  if (len <= 280) return '34px'
  return '28px'
})

function updateScale() {
  const maxW = Math.min(window.innerWidth - 40, 420)
  previewScale.value = Math.max(0.24, maxW / 1080)
}

function addSlide() {
  slides.value.push(parseTextToSlide('Poin lanjutan utasan...\n\nTulis detail atau contoh nyata di bagian ini.'))
  currentIndex.value = slides.value.length - 1
}

function onEditHandle(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  if (val) displayHandle.value = val.startsWith('@') ? val : `@${val}`
}

function onEditHeadline(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  slides.value[currentIndex.value].headline = val
  slides.value[currentIndex.value].rawText = [val, slides.value[currentIndex.value].subtext].filter(Boolean).join('\n\n')
}

function onEditSubtext(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  slides.value[currentIndex.value].subtext = val
  slides.value[currentIndex.value].rawText = [slides.value[currentIndex.value].headline, val].filter(Boolean).join('\n\n')
}

function onEditFullBody(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  slides.value[currentIndex.value] = parseTextToSlide(val)
}

function handleCustomImage(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (ev) => {
    if (ev.target?.result) {
      customImages[currentIndex.value] = ev.target.result as string
    }
  }
  reader.readAsDataURL(file)
  input.value = ''
}

function loadFromStackSelection() {
  const stack = threadStacks.value[selectedStackIndex.value]
  if (!stack || stack.parts.length === 0) return
  slides.value = stack.parts.map(parseTextToSlide)
  currentIndex.value = 0
}

// Rekonstruksi rantai utasan (parent_id & sequence_number) dari scheduled_posts
function buildThreadStacks(rows: any[]): ThreadStack[] {
  const byId = new Map<string, any>()
  const childrenByParent = new Map<string, any[]>()

  for (const r of rows) {
    byId.set(r.id, r)
    if (r.parent_id) {
      const arr = childrenByParent.get(r.parent_id) || []
      arr.push(r)
      childrenByParent.set(r.parent_id, arr)
    }
  }

  const roots = rows.filter(r => !r.parent_id || !byId.has(r.parent_id))
  const stacks: ThreadStack[] = []

  for (const root of roots) {
    const chain: any[] = [root]
    let curr = root
    const visited = new Set<string>([root.id])
    while (true) {
      const kids = (childrenByParent.get(curr.id) || []).sort(
        (a, b) => (a.sequence_number || 0) - (b.sequence_number || 0)
      )
      const next = kids.find(k => !visited.has(k.id))
      if (!next) break
      visited.add(next.id)
      chain.push(next)
      curr = next
    }
    const parts = chain.map(c => (c.text || '').trim()).filter(Boolean)
    if (parts.length > 0) {
      stacks.push({
        id: root.id,
        scheduled_for: root.scheduled_for,
        status: root.status,
        parts
      })
    }
  }

  return stacks
}

async function renderCurrentSlideToBlob(): Promise<Blob | null> {
  if (!artboardRef.value) return null
  if (document.activeElement instanceof HTMLElement) {
    document.activeElement.blur()
  }
  const hadGuides = showGuides.value
  showGuides.value = false
  try {
    return await toBlob(artboardRef.value, {
      width: 1080,
      height: nativeHeight.value,
      pixelRatio: 2,
      style: {
        transform: 'scale(1)',
        transformOrigin: 'top left',
        margin: '0'
      }
    })
  } finally {
    showGuides.value = hadGuides
  }
}

async function attachToComposer() {
  isRendering.value = true
  try {
    const blob = await renderCurrentSlideToBlob()
    if (!blob) throw new Error('Gagal merender visual')
    const file = new File([blob], `ixiera-studio-${Date.now()}.png`, { type: 'image/png' })
    composerStore.setStudioGeneratedFile(file)
    router.push('/content/create')
  } catch (err: any) {
    alert('Gagal memproses gambar: ' + (err.message || err))
  } finally {
    isRendering.value = false
  }
}

async function exportSinglePNG() {
  if (!artboardRef.value) return
  isRendering.value = true
  const hadGuides = showGuides.value
  showGuides.value = false
  try {
    const dataUrl = await toPng(artboardRef.value, {
      width: 1080,
      height: nativeHeight.value,
      pixelRatio: 2,
      style: {
        transform: 'scale(1)',
        transformOrigin: 'top left',
        margin: '0'
      }
    })
    const link = document.createElement('a')
    link.download = `ixiera-part-${String(currentIndex.value + 1).padStart(2, '0')}-${currentFormat.value}.png`
    link.href = dataUrl
    link.click()
  } finally {
    showGuides.value = hadGuides
    isRendering.value = false
  }
}

async function exportAllPNGs() {
  isRendering.value = true
  const savedIdx = currentIndex.value
  try {
    for (let i = 0; i < slides.value.length; i++) {
      currentIndex.value = i
      await new Promise(r => setTimeout(r, 150))
      await exportSinglePNG()
    }
  } finally {
    currentIndex.value = savedIdx
    isRendering.value = false
  }
}

onMounted(async () => {
  updateScale()
  window.addEventListener('resize', updateScale)

  let hasLoadedFromComposer = false

  // 1. Cek kiriman langsung dari Composer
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

  // 2. Auto-connect ke akun aktif & antrean jadwal (termasuk utasan stack berantai)
  await accountStore.fetchAccounts()
  const activeAcc =
    accountStore.accounts.find((a: any) => a.id === accountStore.activeAccountId) ||
    accountStore.accounts[0]

  if (activeAcc) {
    if (!composerStore.studioUsername && activeAcc.username) {
      displayHandle.value = activeAcc.username.startsWith('@') ? activeAcc.username : `@${activeAcc.username}`
    }

    const { data: posts } = await supabase
      .schema('threads')
      .from('scheduled_posts')
      .select('id, text, scheduled_for, status, parent_id, sequence_number')
      .eq('account_id', activeAcc.id)
      .order('created_at', { ascending: false })
      .limit(60)

    if (posts && posts.length > 0) {
      const stacks = buildThreadStacks(posts)
      threadStacks.value = stacks

      // Kalau user buka Visual Studio langsung tanpa bawa teks dari Composer, auto-load utasan terbaru dari antrean!
      if (!hasLoadedFromComposer && stacks.length > 0) {
        selectedStackIndex.value = 0
        slides.value = stacks[0].parts.map(parseTextToSlide)
        currentIndex.value = 0
      }
    }
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateScale)
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

.font-editorial {
  font-family: 'Instrument Serif', Georgia, serif;
}

.font-tech {
  font-family: 'JetBrains Mono', monospace;
}

.poster-light {
  --bg-canvas: #F6F5F0;
  --bg-card: #FFFFFF;
  --bg-subtle: #ECEAE2;
  --text-primary: #141414;
  --text-secondary: #484844;
  --text-muted: #767570;
  --border-hairline: #D4D2C8;
  --border-strong: #141414;
  --invert-bg: #141414;
  --invert-fg: #F6F5F0;
  --grid-dot: rgba(20, 20, 20, 0.08);
  --guide-line: rgba(20, 20, 20, 0.14);
}

.poster-dark {
  --bg-canvas: #0B0B0B;
  --bg-card: #131313;
  --bg-subtle: #1B1B1B;
  --text-primary: #F6F5F0;
  --text-secondary: #B5B4AE;
  --text-muted: #7A7974;
  --border-hairline: #2A2A2A;
  --border-strong: #F6F5F0;
  --invert-bg: #F6F5F0;
  --invert-fg: #0B0B0B;
  --grid-dot: rgba(246, 245, 240, 0.08);
  --guide-line: rgba(246, 245, 240, 0.14);
}

.studio-artboard {
  width: 1080px;
  height: 1920px;
  background-color: var(--bg-canvas);
  color: var(--text-primary);
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 68px 72px;
  transform-origin: top left;
  overflow: hidden;
  background-image: radial-gradient(var(--grid-dot) 1.25px, transparent 0);
  background-size: 28px 28px;
}

.studio-artboard.format-feed {
  height: 1350px;
  padding: 52px 72px;
}

.grid-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 30;
  display: none;
  background-image:
    linear-gradient(to right, var(--guide-line) 1px, transparent 1px),
    linear-gradient(to bottom, var(--guide-line) 1px, transparent 1px);
  background-size: 135px 135px;
}

.studio-artboard.show-guides .grid-overlay {
  display: block;
}

.css-ticket-divider {
  position: relative;
  border-top: 2px dashed var(--border-hairline);
  margin: 36px 0;
}

.css-ticket-divider::before,
.css-ticket-divider::after {
  content: "";
  position: absolute;
  top: -18px;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background-color: var(--bg-canvas);
  border: 1px solid var(--border-strong);
}

.css-ticket-divider::before {
  left: -58px;
}

.css-ticket-divider::after {
  right: -58px;
}

[contenteditable="true"] {
  outline: none;
  border-radius: 4px;
}

[contenteditable="true"]:hover {
  box-shadow: 0 0 0 2px rgba(128, 128, 128, 0.35);
}

[contenteditable="true"]:focus {
  box-shadow: 0 0 0 2px #3B82F6;
}
</style>

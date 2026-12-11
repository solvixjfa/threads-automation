<template>
  <div class="flex flex-col items-center justify-center py-2">
    <div class="text-[11px] font-mono theme-text-muted mb-3">
      {{ format === 'story' ? '1080 × 1920 PX (STORY 9:16)' : '1080 × 1350 PX (FEED 4:5)' }} • KLIK TEKS UNTUK EDIT LANGSUNG
    </div>

    <div
      class="relative shadow-2xl rounded-xl overflow-hidden border theme-border bg-zinc-900"
      :style="{ width: `${Math.round(1080 * previewScale)}px`, height: `${Math.round(nativeHeight * previewScale)}px` }"
    >
      <div
        ref="artboardEl"
        class="studio-artboard"
        :class="[
          theme === 'light' ? 'poster-light' : 'poster-dark',
          `accent-${accent}`,
          `layout-${layout}`,
          format === 'feed' ? 'format-feed' : ''
        ]"
        :style="{ transform: `scale(${previewScale})` }"
      >
        <div v-if="layout === 'aurora'" class="aurora-mesh"></div>

        <div v-if="showSafeZone && !isRendering" class="safe-zone-overlay">
          <div class="safe-top">AREA UI INSTAGRAM STORY (AVATAR &amp; BAR WAKTU)</div>
          <div class="safe-bottom">AREA KOLOM BALAS &amp; TOMBOL SHARE BAWAH</div>
        </div>

        <!-- HEADER POSTER -->
        <header class="flex items-center justify-between gap-4 pb-6 border-b relative z-10" style="border-color: var(--border-hairline);">
          <div class="flex items-center gap-4 min-w-0">
            <div class="w-16 h-16 rounded-full overflow-hidden flex items-center justify-center font-bold text-2xl border-2 shrink-0" style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--accent-color);">
              <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
              <span v-else>{{ avatarInitials }}</span>
            </div>
            <div class="min-w-0">
              <div
                contenteditable="true"
                @blur="onEditHandle"
                class="font-bold tracking-tight leading-tight whitespace-nowrap"
                style="font-size: 36px;"
              >{{ displayHandle }}</div>
              <div class="font-tech text-base mt-1 whitespace-nowrap" style="color: var(--text-muted);">
                {{ displayName || 'Threads Series' }}
              </div>
            </div>
          </div>

          <div
            class="font-tech text-lg font-bold uppercase tracking-widest px-6 py-2.5 rounded-full border whitespace-nowrap shrink-0"
            style="border-color: var(--border-hairline); color: var(--text-secondary); background-color: var(--bg-card);"
          >
            {{ slides.length > 1 ? `PART ${String(currentIndex + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}` : 'THREADS' }}
          </div>
        </header>

        <!-- 01. DUAL EDITORIAL CARDS (SERIF BESAR + DUA KARTU PREVIEW TANPA INPUT PALSU) -->
        <div v-if="layout === 'editorial'" class="flex-1 flex flex-col justify-between relative z-10" :class="format === 'feed' ? 'my-4' : 'my-7'">
          <div class="space-y-6">
            <h1
              contenteditable="true"
              @blur="onEditHeadline"
              class="font-editorial tracking-tight leading-[1.03] whitespace-pre-line"
              :style="{ fontSize: dynamicHeadlineSize }"
              v-html="formatHighlightedHtml(currentSlide.headline, autoHighlight)"
            ></h1>

            <p
              v-if="cleanSubtext"
              contenteditable="true"
              @blur="onEditSubtext"
              class="leading-[1.45] whitespace-pre-line font-normal"
              :style="{ fontSize: format === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
              v-html="formatHighlightedHtml(cleanSubtext, autoHighlight)"
            ></p>
          </div>

          <div v-if="customImage" class="rounded-3xl overflow-hidden border my-4" style="border-color: var(--border-strong); height: 460px;">
            <img :src="customImage" class="w-full h-full object-cover" />
          </div>

          <!-- Dual Tilted Preview Cards (Bersih tanpa kotak input palsu) -->
          <div v-else class="grid grid-cols-2 gap-7 pt-4 pb-2 items-stretch">
            <div
              class="rounded-[30px] p-8 border flex flex-col justify-between shadow-xl"
              style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong); transform: rotate(-2deg); min-height: 445px;"
            >
              <div>
                <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: rgba(128,128,128,0.28);">
                  <div class="w-10 h-10 rounded-full overflow-hidden flex items-center justify-center font-bold text-sm border shrink-0" style="border-color: rgba(128,128,128,0.5);">
                    <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                    <span v-else>{{ avatarInitials }}</span>
                  </div>
                  <span class="font-tech text-xs tracking-wider opacity-70 whitespace-nowrap">{{ previewCardLeft.tag }}</span>
                </div>
                <div contenteditable="true" class="font-editorial leading-[1.08] whitespace-pre-line" style="font-size: 42px;">
                  {{ previewCardLeft.title }}
                </div>
                <p v-if="previewCardLeft.desc" contenteditable="true" class="mt-4 leading-[1.4] opacity-80 whitespace-pre-line" style="font-size: 21px;">
                  {{ previewCardLeft.desc }}
                </p>
              </div>
              <div class="pt-4 mt-5 border-t flex items-center justify-between font-tech text-xs opacity-70" style="border-color: rgba(128,128,128,0.28);">
                <span class="whitespace-nowrap">{{ displayHandle }}</span>
                <span>01</span>
              </div>
            </div>

            <div
              class="rounded-[30px] p-8 border flex flex-col justify-between shadow-xl"
              style="background-color: var(--bg-card); color: var(--text-primary); border-color: var(--border-strong); transform: rotate(2deg); min-height: 445px;"
            >
              <div>
                <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: var(--border-hairline);">
                  <span class="px-3 py-1 rounded-full font-tech text-xs font-bold" style="background-color: var(--accent-color); color: var(--accent-fg);">
                    {{ previewCardRight.tag }}
                  </span>
                  <span class="font-tech text-xs opacity-60">SWIPE →</span>
                </div>
                <div contenteditable="true" class="font-editorial leading-[1.08] whitespace-pre-line" style="font-size: 42px;">
                  {{ previewCardRight.title }}
                </div>
                <p v-if="previewCardRight.desc" contenteditable="true" class="mt-4 leading-[1.4] opacity-80 whitespace-pre-line" style="font-size: 21px;">
                  {{ previewCardRight.desc }}
                </p>
              </div>
              <div class="pt-4 mt-5 border-t flex items-center justify-between font-tech text-xs opacity-70" style="border-color: var(--border-hairline);">
                <span class="whitespace-nowrap">{{ displayHandle }}</span>
                <span>02</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 02. STACKED CAROUSEL DECK (TUMPUKAN KARTU SWIPE) -->
        <div v-else-if="layout === 'brutalist'" class="flex-1 flex flex-col justify-center relative z-10 my-6">
          <div class="relative mx-auto w-full">
            <!-- Kartu Tumpukan Belakang 2 -->
            <div
              class="rounded-[38px] border-2 h-full w-[88%] mx-auto -mb-10 opacity-45"
              style="background-color: var(--bg-subtle); border-color: var(--border-strong); height: 64px;"
            ></div>
            <!-- Kartu Tumpukan Belakang 1 -->
            <div
              class="rounded-[38px] border-2 h-full w-[94%] mx-auto -mb-10 opacity-75"
              style="background-color: var(--bg-card); border-color: var(--border-strong); height: 68px;"
            ></div>

            <!-- Kartu Utama Depan -->
            <div
              class="relative rounded-[40px] p-11 border-2 shadow-2xl space-y-8"
              style="background-color: var(--bg-card); border-color: var(--border-strong);"
            >
              <div class="flex items-center justify-between">
                <span
                  class="px-5 py-2 rounded-full font-tech text-base font-bold uppercase tracking-wider"
                  style="background-color: var(--accent-color); color: var(--accent-fg);"
                >
                  SLIDE {{ String(currentIndex + 1).padStart(2, '0') }} / {{ String(slides.length).padStart(2, '0') }}
                </span>
                <span class="font-tech text-base font-bold" style="color: var(--text-muted);">
                  {{ slides.length > 1 && currentIndex < slides.length - 1 ? 'GESER KIRI →' : 'SELESAI ✓' }}
                </span>
              </div>

              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-bold tracking-tight leading-[1.08] whitespace-pre-line"
                :style="{ fontSize: format === 'feed' ? '56px' : '68px' }"
                v-html="formatHighlightedHtml(currentSlide.headline, autoHighlight)"
              ></h1>

              <p
                v-if="cleanSubtext"
                contenteditable="true"
                @blur="onEditSubtext"
                class="leading-[1.46] whitespace-pre-line font-normal"
                :style="{ fontSize: format === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
                v-html="formatHighlightedHtml(cleanSubtext, autoHighlight)"
              ></p>

              <div v-if="customImage" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-hairline); height: 360px;">
                <img :src="customImage" class="w-full h-full object-cover" />
              </div>

              <!-- Preview Slide Selanjutnya di Dalam Deck -->
              <div
                v-else-if="slides[currentIndex + 1]"
                class="p-6 rounded-2xl border flex items-center justify-between gap-4"
                style="background-color: var(--bg-subtle); border-color: var(--border-hairline);"
              >
                <div class="min-w-0">
                  <div class="font-tech text-xs font-bold uppercase tracking-wider" style="color: var(--accent-color);">
                    NEXT • PART 0{{ currentIndex + 2 }}
                  </div>
                  <div class="font-semibold text-2xl truncate mt-1">
                    {{ smartTruncate(slides[currentIndex + 1].headline, 46) }}
                  </div>
                </div>
                <div
                  class="w-12 h-12 rounded-full flex items-center justify-center font-bold text-xl shrink-0"
                  style="background-color: var(--invert-bg); color: var(--invert-fg);"
                >
                  →
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 03. AURORA GLASS SPLIT -->
        <div v-else-if="layout === 'aurora'" class="flex-1 flex flex-col justify-center relative z-10 my-6">
          <div class="glass-panel rounded-[44px] p-12 space-y-8">
            <div class="flex items-center justify-between">
              <div class="inline-flex items-center gap-3 px-5 py-2.5 rounded-full border whitespace-nowrap" style="border-color: var(--border-hairline); background-color: rgba(255,255,255,0.12);">
                <span class="w-3 h-3 rounded-full shrink-0" style="background-color: var(--accent-color);"></span>
                <span class="font-tech text-base font-bold tracking-wider uppercase">CAROUSEL • 0{{ currentIndex + 1 }}</span>
              </div>
              <span class="font-editorial italic text-4xl opacity-60">No. 0{{ currentIndex + 1 }}</span>
            </div>

            <h1
              contenteditable="true"
              @blur="onEditHeadline"
              class="font-bold tracking-tight leading-[1.12] whitespace-pre-line"
              :style="{ fontSize: format === 'feed' ? '58px' : '70px' }"
              v-html="formatHighlightedHtml(currentSlide.headline, autoHighlight)"
            ></h1>

            <p
              v-if="cleanSubtext"
              contenteditable="true"
              @blur="onEditSubtext"
              class="leading-[1.48] whitespace-pre-line"
              :style="{ fontSize: format === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
              v-html="formatHighlightedHtml(cleanSubtext, autoHighlight)"
            ></p>

            <div v-if="customImage" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-hairline); height: 380px;">
              <img :src="customImage" class="w-full h-full object-cover" />
            </div>

            <div class="pt-7 border-t flex items-center justify-between gap-4" style="border-color: var(--border-hairline);">
              <div class="flex items-center gap-4 min-w-0">
                <div class="w-12 h-12 rounded-full overflow-hidden flex items-center justify-center font-bold text-lg shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                  <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                  <span v-else>{{ avatarInitials }}</span>
                </div>
                <span class="font-bold text-2xl truncate">{{ displayHandle }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span
                  v-for="(_, dotIdx) in slides"
                  :key="dotIdx"
                  class="h-2.5 rounded-full transition-all"
                  :style="{
                    width: dotIdx === currentIndex ? '32px' : '10px',
                    backgroundColor: dotIdx === currentIndex ? 'var(--accent-color)' : 'var(--border-hairline)'
                  }"
                ></span>
              </div>
            </div>
          </div>
        </div>

        <!-- 04. SPOTLIGHT QUOTE (STORY & REELS HOOK) -->
        <div v-else-if="layout === 'magazine'" class="flex-1 flex flex-col justify-between relative z-10 my-6">
          <div class="flex items-center justify-between">
            <span class="font-editorial leading-none select-none" style="font-size: 160px; color: var(--accent-color);">“</span>
            <div class="text-right font-tech">
              <div class="text-xs uppercase tracking-widest" style="color: var(--text-muted);">SERIES INDEX</div>
              <div class="text-3xl font-bold mt-1">0{{ currentIndex + 1 }} / 0{{ slides.length }}</div>
            </div>
          </div>

          <div class="space-y-8 my-auto">
            <h1
              contenteditable="true"
              @blur="onEditHeadline"
              class="font-editorial italic tracking-tight leading-[1.05] whitespace-pre-line"
              :style="{ fontSize: format === 'feed' ? '74px' : '90px' }"
              v-html="formatHighlightedHtml(currentSlide.headline, autoHighlight)"
            ></h1>

            <div class="w-24 h-1.5 rounded-full" style="background-color: var(--accent-color);"></div>

            <p
              v-if="cleanSubtext"
              contenteditable="true"
              @blur="onEditSubtext"
              class="leading-[1.48] whitespace-pre-line"
              :style="{ fontSize: format === 'feed' ? '28px' : '34px', color: 'var(--text-secondary)' }"
              v-html="formatHighlightedHtml(cleanSubtext, autoHighlight)"
            ></p>

            <div v-if="customImage" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-strong); height: 360px;">
              <img :src="customImage" class="w-full h-full object-cover" />
            </div>
          </div>

          <div class="p-6 rounded-3xl border flex items-center justify-between gap-4" style="background-color: var(--bg-card); border-color: var(--border-hairline);">
            <div class="flex items-center gap-4 min-w-0">
              <div class="w-12 h-12 rounded-full overflow-hidden flex items-center justify-center font-bold text-lg shrink-0" style="background-color: var(--invert-bg); color: var(--invert-fg);">
                <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                <span v-else>{{ avatarInitials }}</span>
              </div>
              <div class="min-w-0">
                <div class="font-bold text-xl truncate">{{ displayHandle }}</div>
                <div class="font-tech text-xs" style="color: var(--text-muted);">Simpan &amp; bagikan utasan ini</div>
              </div>
            </div>
            <span class="px-5 py-2.5 rounded-full font-tech text-sm font-bold whitespace-nowrap" style="background-color: var(--accent-color); color: var(--accent-fg);">
              {{ slides.length > 1 && currentIndex < slides.length - 1 ? `Part ${currentIndex + 2} →` : 'Follow' }}
            </span>
          </div>
        </div>

        <!-- 05. SWISS GRID POSTER -->
        <div v-else-if="layout === 'terminal'" class="flex-1 flex flex-col justify-between relative z-10 my-6">
          <div class="rounded-[32px] border-2 overflow-hidden flex-1 flex flex-col justify-between shadow-xl" style="background-color: var(--bg-card); border-color: var(--border-strong);">
            <div class="grid grid-cols-3 border-b-2 font-tech text-sm font-bold" style="border-color: var(--border-strong); background-color: var(--bg-subtle);">
              <div class="px-6 py-4 border-r-2 truncate" style="border-color: var(--border-strong);">{{ displayHandle }}</div>
              <div class="px-6 py-4 border-r-2 text-center" style="border-color: var(--border-strong);">SLIDE 0{{ currentIndex + 1 }}</div>
              <div class="px-6 py-4 text-right" style="color: var(--accent-color);">2026 EDITION</div>
            </div>

            <div class="p-11 flex-1 flex flex-col justify-center space-y-8">
              <div class="inline-block self-start px-4 py-1.5 font-tech text-sm font-bold uppercase tracking-widest border" style="border-color: var(--border-strong); background-color: var(--accent-color); color: var(--accent-fg);">
                KEY POINT // 0{{ currentIndex + 1 }}
              </div>

              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-bold tracking-tight leading-[1.1] whitespace-pre-line"
                :style="{ fontSize: format === 'feed' ? '56px' : '68px' }"
                v-html="formatHighlightedHtml(currentSlide.headline, autoHighlight)"
              ></h1>

              <div v-if="cleanSubtext" class="pt-6 border-t" style="border-color: var(--border-hairline);">
                <p
                  contenteditable="true"
                  @blur="onEditSubtext"
                  class="leading-[1.46] whitespace-pre-line"
                  :style="{ fontSize: format === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
                  v-html="formatHighlightedHtml(cleanSubtext, autoHighlight)"
                ></p>
              </div>

              <div v-if="customImage" class="rounded-2xl overflow-hidden border" style="border-color: var(--border-hairline); height: 320px;">
                <img :src="customImage" class="w-full h-full object-cover" />
              </div>
            </div>

            <div class="px-8 py-4 border-t-2 flex items-center justify-between font-tech text-sm font-bold" style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong);">
              <span>CAROUSEL ARCHIVE</span>
              <span>{{ slides.length > 1 ? `PART ${currentIndex + 1} OF ${slides.length} →` : 'THREADS POST' }}</span>
            </div>
          </div>
        </div>

        <!-- 06. THREADS NATIVE CARD -->
        <div v-else class="flex-1 flex flex-col justify-center relative z-10 my-6">
          <div class="rounded-[40px] p-11 border-2 shadow-2xl" style="background-color: var(--bg-card); border-color: var(--border-strong);">
            <div class="flex gap-6">
              <div class="flex flex-col items-center shrink-0">
                <div class="w-20 h-20 rounded-full overflow-hidden flex items-center justify-center font-bold text-3xl border-2" style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--accent-color);">
                  <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                  <span v-else>{{ avatarInitials }}</span>
                </div>
                <div class="w-1 flex-1 my-4 rounded-full" style="background-color: var(--border-hairline);"></div>
                <div class="w-10 h-10 rounded-full flex items-center justify-center font-tech text-sm font-bold border" style="border-color: var(--border-hairline); color: var(--text-muted);">
                  {{ currentIndex + 1 }}
                </div>
              </div>

              <div class="flex-1 min-w-0 space-y-6 pb-2">
                <div class="flex items-center justify-between gap-3">
                  <div class="flex items-center gap-2.5 min-w-0">
                    <span class="text-3xl font-bold tracking-tight truncate">{{ displayHandle.replace('@', '') }}</span>
                    <span class="w-7 h-7 rounded-full flex items-center justify-center text-sm font-bold shrink-0" style="background-color: #0095F6; color: #FFFFFF;">✓</span>
                  </div>
                  <span class="font-tech text-base px-4 py-1.5 rounded-xl whitespace-nowrap shrink-0" style="background-color: var(--bg-subtle); color: var(--text-secondary);">
                    {{ currentIndex + 1 }} / {{ slides.length }}
                  </span>
                </div>

                <div
                  contenteditable="true"
                  @blur="onEditFullBody"
                  class="leading-[1.42] whitespace-pre-line font-normal"
                  :style="{ fontSize: dynamicCardTextSize }"
                  v-html="formatHighlightedHtml(currentSlide.rawText, autoHighlight)"
                ></div>

                <div v-if="customImage" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-hairline); height: 400px;">
                  <img :src="customImage" class="w-full h-full object-cover" />
                </div>

                <div class="pt-5 border-t flex items-center justify-between gap-4" style="border-color: var(--border-hairline);">
                  <div class="flex items-center gap-6 font-tech text-lg font-semibold whitespace-nowrap" style="color: var(--text-secondary);">
                    <span>♡ Like</span>
                    <span>💬 Reply</span>
                    <span>↻ Repost</span>
                  </div>
                  <span class="font-tech text-sm font-bold px-4 py-2 rounded-full whitespace-nowrap shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                    {{ slides.length > 1 && currentIndex < slides.length - 1 ? 'Part ' + (currentIndex + 2) + ' →' : 'Simpan Utasan' }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- FOOTER POSTER -->
        <footer class="pt-5 border-t flex items-center justify-between gap-4 relative z-10" style="border-color: var(--border-hairline);">
          <span contenteditable="true" class="font-tech text-lg whitespace-nowrap" style="color: var(--text-secondary);">
            {{ displayHandle }} • Carousel &amp; Story
          </span>
          <span contenteditable="true" class="font-tech text-xl font-bold tracking-tight whitespace-nowrap">
            threads.net/{{ displayHandle.replace('@', '') }}
          </span>
        </footer>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import type { SlideItem, StudioAccentId, StudioFormatMode, StudioLayoutId, StudioThemeMode } from '../../types/studio'
import { formatHighlightedHtml, smartTruncate } from '../../utils/studioText'

const props = defineProps<{
  slides: SlideItem[]
  currentIndex: number
  format: StudioFormatMode
  theme: StudioThemeMode
  layout: StudioLayoutId
  accent: StudioAccentId
  autoHighlight: boolean
  showSafeZone: boolean
  isRendering: boolean
  previewScale: number
  displayHandle: string
  displayName: string
  avatarDataUrl: string
  customImage?: string
}>()

const emit = defineEmits<{
  (e: 'update:displayHandle', val: string): void
  (e: 'update:slide', index: number, slide: SlideItem): void
}>()

const artboardEl = ref<HTMLElement | null>(null)
defineExpose({ artboardEl })

const currentSlide = computed(() => props.slides[props.currentIndex] || props.slides[0])
const nativeHeight = computed(() => (props.format === 'feed' ? 1350 : 1920))

const avatarInitials = computed(() => {
  const clean = props.displayHandle.replace('@', '').trim()
  return clean.slice(0, 2).toUpperCase() || 'IX'
})

const cleanSubtext = computed(() => {
  return currentSlide.value.subtext
    .split('\n')
    .filter(line => !/^https?:\/\/\S+$/i.test(line.trim()))
    .join('\n')
    .trim()
})

const previewCardLeft = computed(() => {
  const next1 = props.slides[props.currentIndex + 1]
  if (next1) {
    return {
      tag: `PART 0${props.currentIndex + 2}`,
      title: smartTruncate(next1.headline, 62),
      desc: smartTruncate(next1.subtext, 92)
    }
  }
  const paragraphs = cleanSubtext.value
    .split('\n')
    .map(s => s.replace(/https?:\/\/[^\s]+/gi, '').trim())
    .filter(s => s.length > 8)

  return {
    tag: 'POIN 01',
    title: smartTruncate(paragraphs[0] || currentSlide.value.headline, 60),
    desc: smartTruncate(paragraphs[1] || 'Insight utama dari pembahasan ini.', 88)
  }
})

const previewCardRight = computed(() => {
  const next2 = props.slides[props.currentIndex + 2]
  if (next2) {
    return {
      tag: `PART 0${props.currentIndex + 3}`,
      title: smartTruncate(next2.headline, 62),
      desc: smartTruncate(next2.subtext, 92)
    }
  }
  const paragraphs = cleanSubtext.value
    .split('\n')
    .map(s => s.replace(/https?:\/\/[^\s]+/gi, '').trim())
    .filter(s => s.length > 8)

  const secondTitle = paragraphs[1] && paragraphs[1] !== paragraphs[0]
    ? paragraphs[1]
    : 'Simpan & bagikan utasan lengkapnya.'

  return {
    tag: 'POIN 02',
    title: smartTruncate(secondTitle, 60),
    desc: smartTruncate(paragraphs[2] || `Ikuti pembahasan lengkap di ${props.displayHandle}`, 88)
  }
})

const dynamicHeadlineSize = computed(() => {
  const len = currentSlide.value.headline.length
  const isFeed = props.format === 'feed'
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

function onEditHandle(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  if (val) emit('update:displayHandle', val.startsWith('@') ? val : `@${val}`)
}

function onEditHeadline(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  emit('update:slide', props.currentIndex, {
    ...currentSlide.value,
    headline: val,
    rawText: [val, currentSlide.value.subtext].filter(Boolean).join('\n\n')
  })
}

function onEditSubtext(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  emit('update:slide', props.currentIndex, {
    ...currentSlide.value,
    subtext: val,
    rawText: [currentSlide.value.headline, val].filter(Boolean).join('\n\n')
  })
}

function onEditFullBody(e: FocusEvent) {
  const val = (e.target as HTMLElement).innerText.trim()
  emit('update:slide', props.currentIndex, {
    rawText: val,
    headline: val.split('\n')[0] || val,
    subtext: val.split('\n').slice(1).join('\n\n')
  })
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

.font-editorial { font-family: 'Instrument Serif', Georgia, serif; }
.font-tech { font-family: 'JetBrains Mono', monospace; }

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
}

.accent-mono { --accent-color: var(--invert-bg); --accent-fg: var(--invert-fg); --hl-bg: rgba(250, 204, 21, 0.35); }
.accent-emerald { --accent-color: #10b981; --accent-fg: #052e16; --hl-bg: rgba(16, 185, 129, 0.25); }
.accent-amber { --accent-color: #f59e0b; --accent-fg: #1c1917; --hl-bg: rgba(245, 158, 11, 0.28); }
.accent-cobalt { --accent-color: #3b82f6; --accent-fg: #ffffff; --hl-bg: rgba(59, 130, 246, 0.25); }
.accent-crimson { --accent-color: #ef4444; --accent-fg: #ffffff; --hl-bg: rgba(239, 68, 68, 0.25); }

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

.studio-artboard.layout-brutalist,
.studio-artboard.layout-thread {
  background-image: none;
}

.studio-artboard.format-feed {
  height: 1350px;
  padding: 52px 72px;
}

.aurora-mesh {
  position: absolute;
  inset: -120px;
  z-index: 0;
  background:
    radial-gradient(circle at 18% 22%, rgba(59, 130, 246, 0.32), transparent 48%),
    radial-gradient(circle at 82% 28%, rgba(16, 185, 129, 0.28), transparent 46%),
    radial-gradient(circle at 50% 82%, rgba(245, 158, 11, 0.24), transparent 52%);
  filter: blur(50px);
}

.glass-panel {
  background: rgba(255, 255, 255, 0.68);
  border: 2px solid rgba(255, 255, 255, 0.85);
  box-shadow: 0 32px 64px rgba(0, 0, 0, 0.12);
}

.poster-dark .glass-panel {
  background: rgba(22, 22, 26, 0.74);
  border: 2px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 32px 64px rgba(0, 0, 0, 0.55);
}

:deep(.studio-hl) {
  background-color: var(--hl-bg);
  padding: 0 10px;
  border-radius: 8px;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}

.safe-zone-overlay {
  position: absolute;
  inset: 0;
  z-index: 40;
  pointer-events: none;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.safe-top,
.safe-bottom {
  background: rgba(128, 128, 128, 0.16);
  border-color: var(--border-strong);
  color: var(--text-primary);
  font-family: 'JetBrains Mono', monospace;
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.safe-top { height: 220px; border-bottom: 3px dashed var(--border-strong); }
.safe-bottom { height: 260px; border-top: 3px dashed var(--border-strong); }

[contenteditable="true"] { outline: none; border-radius: 4px; }
[contenteditable="true"]:hover { box-shadow: 0 0 0 2px rgba(128, 128, 128, 0.35); }
[contenteditable="true"]:focus { box-shadow: 0 0 0 2px #3B82F6; }
</style>

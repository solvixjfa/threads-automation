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
          6 gaya desain editorial, sinkron antrean terjadwal &amp; utasan stack. Klik teks di poster untuk edit langsung.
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

    <!-- SOURCE PICKER (Sinkron dengan status='scheduled' di Scheduler) -->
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

    <!-- PILIHAN 6 DESAIN VISUAL -->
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

    <!-- TOOLBAR KONTROL & FITUR -->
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
            Light
          </button>
          <button
            type="button"
            @click="currentTheme = 'dark'"
            class="px-2.5 py-1 rounded text-xs font-semibold transition"
            :class="currentTheme === 'dark' ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-text-muted'"
          >
            Dark
          </button>
        </div>

        <!-- Smart Highlight -->
        <button
          type="button"
          @click="autoHighlight = !autoHighlight"
          class="px-2.5 py-1.5 rounded-lg border text-xs font-semibold transition flex items-center gap-1.5"
          :class="autoHighlight ? 'bg-amber-500/15 border-amber-500/50 text-amber-400' : 'theme-border theme-text-muted'"
        >
          <Highlighter class="w-3.5 h-3.5" />
          <span>Highlight: {{ autoHighlight ? 'ON' : 'OFF' }}</span>
        </button>

        <!-- Safe-Zone Simulator -->
        <button
          type="button"
          @click="showSafeZone = !showSafeZone"
          class="px-2.5 py-1.5 rounded-lg border text-xs font-semibold transition flex items-center gap-1.5"
          :class="showSafeZone ? 'bg-sky-500/15 border-sky-500/50 text-sky-400' : 'theme-border theme-text-muted'"
        >
          <ScanLine class="w-3.5 h-3.5" />
          <span>Safe-Zone: {{ showSafeZone ? 'ON' : 'OFF' }}</span>
        </button>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <button
          type="button"
          @click="autoSplitToCarousel"
          class="px-2.5 py-1.5 rounded-lg border theme-border text-xs font-semibold theme-text-muted hover:theme-text transition flex items-center gap-1.5"
        >
          <Scissors class="w-3.5 h-3.5" />
          <span>Auto-Pecah Slide</span>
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
      <button
        v-if="slides.length > 1"
        type="button"
        @click="removeCurrentSlide"
        class="px-2.5 py-1.5 rounded-lg text-xs font-semibold border theme-border text-rose-400 hover:bg-rose-500/10 whitespace-nowrap"
      >
        Hapus Part Ini
      </button>
    </div>

    <!-- STAGE ARTBOARD -->
    <div class="flex flex-col items-center justify-center py-2">
      <div class="text-[11px] font-mono theme-text-muted mb-3">
        {{ currentFormat === 'story' ? '1080 × 1920 PX (STORY 9:16)' : '1080 × 1350 PX (FEED 4:5)' }} • KLIK TEKS UNTUK EDIT LANGSUNG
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
            `accent-${currentAccent}`,
            `layout-${currentLayout}`,
            currentFormat === 'feed' ? 'format-feed' : ''
          ]"
          :style="{ transform: `scale(${previewScale})` }"
        >
          <!-- Background khusus Aurora Glass -->
          <div v-if="currentLayout === 'aurora'" class="aurora-mesh"></div>

          <!-- SAFE-ZONE UI OVERLAY -->
          <div v-if="showSafeZone && !isRendering" class="safe-zone-overlay">
            <div class="safe-top">AREA UI INSTAGRAM STORY (AVATAR &amp; BAR WAKTU)</div>
            <div class="safe-bottom">AREA KOLOM BALAS &amp; TOMBOL SHARE BAWAH</div>
          </div>

          <!-- HEADER POSTER (Fix whitespace-nowrap agar badge tidak pernah turun baris) -->
          <header class="flex items-center justify-between gap-4 pb-6 border-b relative z-10" style="border-color: var(--border-hairline);">
            <div class="flex items-center gap-4 min-w-0">
              <div class="w-16 h-16 rounded-full overflow-hidden flex items-center justify-center font-bold text-2xl border-2 shrink-0" style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--accent-color);">
                <img
                  v-if="avatarDataUrl"
                  :src="avatarDataUrl"
                  class="w-full h-full object-cover"
                />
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
                  {{ displayName || 'Threads Creator' }}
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

          <!-- ============================================================ -->
          <!-- DESAIN 1: SWISS EDITORIAL (Proporsi Tajam & Dual Cards Utuh) -->
          <!-- ============================================================ -->
          <div v-if="currentLayout === 'editorial'" class="flex-1 flex flex-col justify-between relative z-10" :class="currentFormat === 'feed' ? 'my-5' : 'my-7'">
            <div class="space-y-6">
              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-editorial tracking-tight leading-[1.02] whitespace-pre-line"
                :style="{ fontSize: dynamicHeadlineSize }"
                v-html="formatHighlightedHtml(currentSlide.headline)"
              ></h1>

              <!-- Pill Handle Bar -->
              <div class="rounded-2xl px-7 py-4 border flex items-center justify-between gap-4" style="background-color: var(--bg-card); border-color: var(--border-hairline);">
                <span class="font-bold whitespace-nowrap" style="font-size: 28px;">{{ displayHandle }}</span>
                <span class="font-tech text-lg font-bold px-5 py-2 rounded-xl whitespace-nowrap shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                  {{ slides.length > 1 ? `Utasan (${slides.length} Part)` : 'Baca Utasan' }}
                </span>
              </div>

              <p
                v-if="cleanSubtext"
                contenteditable="true"
                @blur="onEditSubtext"
                class="leading-[1.45] whitespace-pre-line font-normal"
                :style="{ fontSize: currentFormat === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
                v-html="formatHighlightedHtml(cleanSubtext)"
              ></p>
            </div>

            <!-- Jika user sisipkan foto custom -->
            <div v-if="customImages[currentIndex]" class="rounded-3xl overflow-hidden border my-4" style="border-color: var(--border-strong); height: 440px;">
              <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
            </div>

            <!-- Dual Tilted Thread Cards (Dengan pemotongan kalimat utuh tanpa terpotong di tengah kata) -->
            <div v-else class="grid grid-cols-2 gap-7 pt-5 pb-2 items-stretch">
              <div
                class="rounded-[28px] p-8 border flex flex-col justify-between shadow-xl"
                style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong); transform: rotate(-1.8deg); min-height: 415px;"
              >
                <div>
                  <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: rgba(128,128,128,0.28);">
                    <div class="w-10 h-10 rounded-full overflow-hidden flex items-center justify-center font-bold text-sm border shrink-0" style="border-color: rgba(128,128,128,0.5);">
                      <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                      <span v-else>@</span>
                    </div>
                    <span class="font-tech text-xs tracking-wider opacity-65 whitespace-nowrap">{{ previewCardLeft.tag }}</span>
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
                class="rounded-[28px] p-8 border flex flex-col justify-between shadow-xl"
                style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong); transform: rotate(1.8deg); min-height: 415px;"
              >
                <div>
                  <div class="flex items-center justify-between pb-4 mb-5 border-b" style="border-color: rgba(128,128,128,0.28);">
                    <div class="w-10 h-10 rounded-full overflow-hidden flex items-center justify-center font-bold text-sm border shrink-0" style="border-color: rgba(128,128,128,0.5);">
                      <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                      <span v-else>@</span>
                    </div>
                    <span class="font-tech text-xs tracking-wider opacity-65 whitespace-nowrap">{{ previewCardRight.tag }}</span>
                  </div>
                  <div contenteditable="true" class="font-editorial leading-[1.08] whitespace-pre-line" style="font-size: 42px;">
                    {{ previewCardRight.title }}
                  </div>
                  <p v-if="previewCardRight.desc" contenteditable="true" class="mt-4 leading-[1.4] opacity-80 whitespace-pre-line" style="font-size: 21px;">
                    {{ previewCardRight.desc }}
                  </p>
                </div>
                <div class="pt-4 mt-5 border-t flex items-center justify-between font-tech text-xs opacity-70" style="border-color: rgba(128,128,128,0.28);">
                  <span class="whitespace-nowrap">{{ displayHandle }}</span>
                  <span>02</span>
                </div>
              </div>
            </div>
          </div>

          <!-- ============================================================ -->
          <!-- DESAIN 2: THREADS NATIVE CARD (Dengan Thread Connector Line) -->
          <!-- ============================================================ -->
          <div v-else-if="currentLayout === 'thread'" class="flex-1 flex flex-col justify-center relative z-10 my-6">
            <div class="rounded-[40px] p-11 border-2 shadow-2xl" style="background-color: var(--bg-card); border-color: var(--border-strong);">
              <div class="flex gap-6">
                <!-- Kolom Kiri: Avatar + Garis Utasan Vertikal -->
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

                <!-- Kolom Kanan: Konten Post -->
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
                    v-html="formatHighlightedHtml(currentSlide.rawText)"
                  ></div>

                  <div v-if="customImages[currentIndex]" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-hairline); height: 400px;">
                    <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
                  </div>

                  <div class="pt-5 border-t flex items-center justify-between gap-4" style="border-color: var(--border-hairline);">
                    <div class="flex items-center gap-6 font-tech text-lg font-semibold whitespace-nowrap" style="color: var(--text-secondary);">
                      <span>♡ Like</span>
                      <span>💬 Reply</span>
                      <span>↻ Repost</span>
                    </div>
                    <span class="font-tech text-sm font-bold px-4 py-2 rounded-full whitespace-nowrap shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                      {{ slides.length > 1 && currentIndex < slides.length - 1 ? 'Lanjut Part ' + (currentIndex + 2) + ' →' : 'Simpan Utasan' }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- ============================================================ -->
          <!-- DESAIN 3: KINETIC MANIFESTO (Bold Editorial Poster)          -->
          <!-- ============================================================ -->
          <div v-else-if="currentLayout === 'brutalist'" class="flex-1 flex flex-col justify-between relative z-10 my-6">
            <div class="flex items-center justify-between">
              <div class="px-6 py-3 font-tech text-xl font-bold uppercase tracking-wider border-4 whitespace-nowrap" style="background-color: var(--accent-color); color: var(--accent-fg); border-color: var(--border-strong);">
                NOTE // 0{{ currentIndex + 1 }}
              </div>
              <div class="font-tech font-bold leading-none select-none opacity-15" style="font-size: 165px;">
                0{{ currentIndex + 1 }}
              </div>
            </div>

            <div class="p-11 border-4 shadow-[16px_16px_0px_var(--border-strong)] space-y-7" style="background-color: var(--bg-card); border-color: var(--border-strong);">
              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-bold tracking-tight leading-[1.08] whitespace-pre-line"
                :style="{ fontSize: currentFormat === 'feed' ? '56px' : '68px' }"
                v-html="formatHighlightedHtml(currentSlide.headline)"
              ></h1>

              <div v-if="cleanSubtext" class="pt-6 border-t-4" style="border-color: var(--border-strong);">
                <p
                  contenteditable="true"
                  @blur="onEditSubtext"
                  class="leading-[1.45] whitespace-pre-line font-medium"
                  :style="{ fontSize: currentFormat === 'feed' ? '26px' : '31px', color: 'var(--text-secondary)' }"
                  v-html="formatHighlightedHtml(cleanSubtext)"
                ></p>
              </div>

              <div v-if="customImages[currentIndex]" class="overflow-hidden border-4 mt-4" style="border-color: var(--border-strong); height: 340px;">
                <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
              </div>
            </div>

            <div class="px-7 py-5 border-4 flex items-center justify-between gap-4 font-tech text-xl font-bold" style="background-color: var(--invert-bg); color: var(--invert-fg); border-color: var(--border-strong);">
              <span class="whitespace-nowrap">{{ displayHandle }}</span>
              <span class="whitespace-nowrap">{{ slides.length > 1 ? `PART ${currentIndex + 1}/${slides.length} →` : 'THREADS SERIAL →' }}</span>
            </div>
          </div>

          <!-- ============================================================ -->
          <!-- DESAIN 4: GLASSMORPHISM STUDIO (Modern Keynote Card)         -->
          <!-- ============================================================ -->
          <div v-else-if="currentLayout === 'aurora'" class="flex-1 flex flex-col justify-center relative z-10 my-6">
            <div class="glass-panel rounded-[44px] p-12 space-y-8">
              <div class="inline-flex items-center gap-3 px-5 py-2.5 rounded-full border whitespace-nowrap" style="border-color: var(--border-hairline); background-color: rgba(255,255,255,0.1);">
                <span class="w-3 h-3 rounded-full shrink-0" style="background-color: var(--accent-color);"></span>
                <span class="font-tech text-base font-bold tracking-wider uppercase">KEY INSIGHT • 0{{ currentIndex + 1 }}</span>
              </div>

              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-bold tracking-tight leading-[1.12] whitespace-pre-line"
                :style="{ fontSize: currentFormat === 'feed' ? '58px' : '70px' }"
                v-html="formatHighlightedHtml(currentSlide.headline)"
              ></h1>

              <p
                v-if="cleanSubtext"
                contenteditable="true"
                @blur="onEditSubtext"
                class="leading-[1.48] whitespace-pre-line"
                :style="{ fontSize: currentFormat === 'feed' ? '27px' : '32px', color: 'var(--text-secondary)' }"
                v-html="formatHighlightedHtml(cleanSubtext)"
              ></p>

              <div v-if="customImages[currentIndex]" class="rounded-3xl overflow-hidden border" style="border-color: var(--border-hairline); height: 380px;">
                <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
              </div>

              <div class="pt-7 border-t flex items-center justify-between gap-4" style="border-color: var(--border-hairline);">
                <div class="flex items-center gap-4 min-w-0">
                  <div class="w-12 h-12 rounded-full overflow-hidden flex items-center justify-center font-bold text-lg shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                    <img v-if="avatarDataUrl" :src="avatarDataUrl" class="w-full h-full object-cover" />
                    <span v-else>{{ avatarInitials }}</span>
                  </div>
                  <span class="font-bold text-2xl truncate">{{ displayHandle }}</span>
                </div>
                <span class="font-tech text-lg opacity-80 whitespace-nowrap shrink-0">Slide {{ currentIndex + 1 }} / {{ slides.length }}</span>
              </div>
            </div>
          </div>

          <!-- ============================================================ -->
          <!-- DESAIN 5: BLUEPRINT SPEC (Dokumentasi & Ringkasan Terstruktur)-->
          <!-- ============================================================ -->
          <div v-else-if="currentLayout === 'terminal'" class="flex-1 flex flex-col justify-between relative z-10 my-6">
            <div class="rounded-[32px] border-2 overflow-hidden flex-1 flex flex-col justify-between shadow-xl" style="background-color: var(--bg-card); border-color: var(--border-strong);">
              <div class="px-8 py-5 border-b flex items-center justify-between gap-4" style="background-color: var(--bg-subtle); border-color: var(--border-hairline);">
                <div class="flex items-center gap-2.5 shrink-0">
                  <span class="w-4 h-4 rounded-full bg-rose-500"></span>
                  <span class="w-4 h-4 rounded-full bg-amber-400"></span>
                  <span class="w-4 h-4 rounded-full bg-emerald-500"></span>
                </div>
                <span class="font-tech text-base truncate" style="color: var(--text-muted);">
                  {{ displayHandle.replace('@', '') }}_note_0{{ currentIndex + 1 }}.md
                </span>
                <span class="font-tech text-sm font-bold px-3.5 py-1 rounded whitespace-nowrap shrink-0" style="background-color: var(--accent-color); color: var(--accent-fg);">
                  SPEC
                </span>
              </div>

              <div class="p-10 flex-1 flex flex-col justify-center space-y-8">
                <div class="flex gap-6">
                  <div class="font-tech text-xl select-none space-y-2 opacity-35 text-right shrink-0">
                    <div>01</div>
                    <div>02</div>
                    <div>03</div>
                    <div>04</div>
                  </div>
                  <div class="flex-1 space-y-5">
                    <div class="font-tech text-base font-bold uppercase tracking-wider" style="color: var(--accent-color);">// CORE_TAKEAWAY</div>
                    <h1
                      contenteditable="true"
                      @blur="onEditHeadline"
                      class="font-bold leading-[1.15] whitespace-pre-line"
                      :style="{ fontSize: currentFormat === 'feed' ? '52px' : '62px' }"
                      v-html="formatHighlightedHtml(currentSlide.headline)"
                    ></h1>
                  </div>
                </div>

                <div v-if="cleanSubtext" class="p-8 rounded-2xl border-l-8 space-y-3" style="background-color: var(--bg-subtle); border-color: var(--accent-color);">
                  <div class="font-tech text-sm font-bold uppercase tracking-wider" style="color: var(--text-muted);">// BREAKDOWN</div>
                  <p
                    contenteditable="true"
                    @blur="onEditSubtext"
                    class="leading-[1.45] whitespace-pre-line"
                    :style="{ fontSize: currentFormat === 'feed' ? '26px' : '30px', color: 'var(--text-secondary)' }"
                    v-html="formatHighlightedHtml(cleanSubtext)"
                  ></p>
                </div>

                <div v-if="customImages[currentIndex]" class="rounded-2xl overflow-hidden border" style="border-color: var(--border-hairline); height: 320px;">
                  <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
                </div>
              </div>

              <div class="px-8 py-4 border-t flex items-center justify-between font-tech text-base" style="background-color: var(--bg-subtle); border-color: var(--border-hairline); color: var(--text-muted);">
                <span class="whitespace-nowrap">THREADS_ARCHIVE</span>
                <span class="whitespace-nowrap">PART {{ currentIndex + 1 }} OF {{ slides.length }}</span>
              </div>
            </div>
          </div>

          <!-- ============================================================ -->
          <!-- DESAIN 6: MONOGRAPH MAGAZINE (Editorial Majalah 2 Kolom)     -->
          <!-- ============================================================ -->
          <div v-else class="flex-1 flex flex-col justify-between relative z-10 my-6">
            <div class="border-b-2 pb-7" style="border-color: var(--border-strong);">
              <div class="flex items-center justify-between font-tech text-base font-bold uppercase tracking-widest mb-4" style="color: var(--accent-color);">
                <span class="whitespace-nowrap">EDITION 0{{ currentIndex + 1 }}</span>
                <span class="whitespace-nowrap">THREADS MONOGRAPH</span>
              </div>
              <h1
                contenteditable="true"
                @blur="onEditHeadline"
                class="font-editorial italic leading-[1.02] whitespace-pre-line"
                :style="{ fontSize: currentFormat === 'feed' ? '80px' : '96px' }"
                v-html="formatHighlightedHtml(currentSlide.headline)"
              ></h1>
            </div>

            <div class="grid grid-cols-12 gap-8 py-6 flex-1 items-center">
              <div class="col-span-4 border-r pr-6 flex flex-col justify-between h-full py-2" style="border-color: var(--border-hairline);">
                <div>
                  <div class="font-tech text-xs uppercase tracking-widest mb-2" style="color: var(--text-muted);">WRITTEN BY</div>
                  <div class="font-bold text-2xl break-words">{{ displayHandle }}</div>
                </div>
                <div class="my-6">
                  <div class="font-editorial leading-none" style="font-size: 130px; color: var(--accent-color);">
                    “
                  </div>
                  <p class="font-tech text-sm leading-relaxed" style="color: var(--text-muted);">
                    Catatan ringkas dari utasan {{ displayHandle }}.
                  </p>
                </div>
                <div class="font-tech text-base font-bold whitespace-nowrap">
                  0{{ currentIndex + 1 }} / 0{{ slides.length }}
                </div>
              </div>

              <div class="col-span-8 flex flex-col justify-center space-y-6">
                <p
                  contenteditable="true"
                  @blur="onEditSubtext"
                  class="leading-[1.48] whitespace-pre-line"
                  :style="{ fontSize: currentFormat === 'feed' ? '28px' : '33px', color: 'var(--text-primary)' }"
                  v-html="formatHighlightedHtml(cleanSubtext || currentSlide.rawText)"
                ></p>

                <div v-if="customImages[currentIndex]" class="rounded-2xl overflow-hidden border" style="border-color: var(--border-strong); height: 340px;">
                  <img :src="customImages[currentIndex]" class="w-full h-full object-cover" />
                </div>
              </div>
            </div>
          </div>

          <!-- FOOTER POSTER -->
          <footer class="pt-5 border-t flex items-center justify-between gap-4 relative z-10" style="border-color: var(--border-hairline);">
            <span contenteditable="true" class="font-tech text-lg whitespace-nowrap" style="color: var(--text-secondary);">
              {{ displayHandle }} • Threads Visual
            </span>
            <span contenteditable="true" class="font-tech text-xl font-bold tracking-tight whitespace-nowrap">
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
import { Sparkles, Download, ImagePlus, Highlighter, ScanLine, Scissors } from 'lucide-vue-next'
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
  mediaUrls: (string | null)[]
}

const router = useRouter()
const composerStore = useComposerStore()
const accountStore = useAccountStore()

const artboardRef = ref<HTMLElement | null>(null)
const currentIndex = ref(0)
const currentFormat = ref<'story' | 'feed'>('story')
const currentTheme = ref<'light' | 'dark'>('light')
const currentLayout = ref<'editorial' | 'thread' | 'brutalist' | 'aurora' | 'terminal' | 'magazine'>('editorial')
const currentAccent = ref<'mono' | 'emerald' | 'amber' | 'cobalt' | 'crimson'>('mono')
const autoHighlight = ref(true)
const showSafeZone = ref(false)
const isRendering = ref(false)
const previewScale = ref(0.36)

const displayHandle = ref('@ixiera.id')
const displayName = ref('')
const avatarDataUrl = ref<string>('')
const customImages = reactive<Record<number, string>>({})

const threadStacks = ref<ThreadStack[]>([])
const selectedStackIndex = ref(0)

const designTemplates = [
  { id: 'editorial' as const, code: '01', name: 'Swiss Editorial', tag: 'Serif + Dual Cards' },
  { id: 'thread' as const, code: '02', name: 'Threads Card', tag: 'UI Utasan Asli' },
  { id: 'brutalist' as const, code: '03', name: 'Kinetic Bold', tag: 'Poster Kontras' },
  { id: 'aurora' as const, code: '04', name: 'Aurora Glass', tag: 'Modern Frosted' },
  { id: 'terminal' as const, code: '05', name: 'Blueprint Spec', tag: 'Struktur & Kode' },
  { id: 'magazine' as const, code: '06', name: 'Monograph', tag: 'Kolom Majalah' }
]

const accentPresets = [
  { id: 'mono' as const, label: 'Monochrome', swatch: '#18181b' },
  { id: 'emerald' as const, label: 'Emerald', swatch: '#10b981' },
  { id: 'amber' as const, label: 'Amber Gold', swatch: '#f59e0b' },
  { id: 'cobalt' as const, label: 'Cobalt Blue', swatch: '#3b82f6' },
  { id: 'crimson' as const, label: 'Crimson', swatch: '#ef4444' }
]

const avatarInitials = computed(() => {
  const clean = displayHandle.value.replace('@', '').trim()
  return clean.slice(0, 2).toUpperCase() || 'IX'
})

// Pemotong teks cerdas: tidak pernah memotong di tengah kata dan menghapus URL mentah
function smartTruncate(text: string, maxLen: number): string {
  const withoutUrls = (text || '')
    .replace(/https?:\/\/[^\s]+/gi, '')
    .replace(/\s+/g, ' ')
    .trim()
  if (withoutUrls.length <= maxLen) return withoutUrls

  // Coba potong di akhir kalimat pertama jika pas
  const firstSentence = withoutUrls.match(/^(.+?[.!?])(?:\s|$)/)
  if (firstSentence && firstSentence[1].length >= 24 && firstSentence[1].length <= maxLen) {
    return firstSentence[1]
  }

  // Potong tepat di spasi terakhir sebelum maxLen
  const cut = withoutUrls.slice(0, maxLen)
  const lastSpace = cut.lastIndexOf(' ')
  if (lastSpace > maxLen * 0.5) {
    return cut.slice(0, lastSpace).replace(/[,;:\-]+$/, '') + '...'
  }
  return cut + '...'
}

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

function formatHighlightedHtml(text: string): string {
  const safe = escapeHtml(text || '')
  if (!autoHighlight.value) return safe
  return safe
    .replace(/\*([^*]+)\*/g, '<span class="studio-hl">$1</span>')
    .replace(/\b(\d+(?:[.,]\d+)?\s*(?:%|x|X|menit|jam|hari|kali|jt|rb|ribu|juta))\b/g, '<span class="studio-hl">$1</span>')
}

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

// Bersihkan baris CTA link mentah di bagian bawah agar poster tetap bersih
const cleanSubtext = computed(() => {
  return currentSlide.value.subtext
    .split('\n')
    .filter(line => !/^https?:\/\/\S+$/i.test(line.trim()))
    .join('\n')
    .trim()
})

// Isi 2 kartu miring bawah dengan pemotongan kalimat utuh (smartTruncate) & bebas URL mentah
const previewCardLeft = computed(() => {
  const next1 = slides.value[currentIndex.value + 1]
  if (next1) {
    return {
      tag: `PART 0${currentIndex.value + 2}`,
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
  const next2 = slides.value[currentIndex.value + 2]
  if (next2) {
    return {
      tag: `PART 0${currentIndex.value + 3}`,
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
    desc: smartTruncate(paragraphs[2] || `Ikuti pembahasan lengkap di ${displayHandle.value}`, 88)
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

function formatShortDate(iso: string): string {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    return d.toLocaleDateString('id-ID', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

async function imageUrlToDataUrl(url: string): Promise<string> {
  if (!url) return ''
  try {
    const res = await fetch(url, { mode: 'cors' })
    if (!res.ok) return ''
    const blob = await res.blob()
    return await new Promise((resolve) => {
      const reader = new FileReader()
      reader.onloadend = () => resolve((reader.result as string) || '')
      reader.onerror = () => resolve('')
      reader.readAsDataURL(blob)
    })
  } catch {
    return ''
  }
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
  const fullText = currentSlide.value.rawText
  const paragraphs = fullText
    .split(/\n+/)
    .map(p => p.trim())
    .filter(Boolean)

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
  if (!stack || stack.parts.length === 0) return
  await applyStackToArtboard(stack)
}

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
    const mediaUrls = chain.map(c => (c.media && typeof c.media === 'object' ? c.media.url || null : null))
    if (parts.length > 0) {
      stacks.push({
        id: root.id,
        scheduled_for: root.scheduled_for,
        status: root.status,
        parts,
        mediaUrls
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
}

async function attachToComposer() {
  isRendering.value = true
  await new Promise(r => setTimeout(r, 60))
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
  await new Promise(r => setTimeout(r, 60))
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
    link.download = `ixiera-${currentLayout.value}-part-${String(currentIndex.value + 1).padStart(2, '0')}.png`
    link.href = dataUrl
    link.click()
  } finally {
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
    if ((activeAcc as any).name) {
      displayName.value = (activeAcc as any).name
    }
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

.accent-mono {
  --accent-color: var(--invert-bg);
  --accent-fg: var(--invert-fg);
  --hl-bg: rgba(250, 204, 21, 0.35);
}

.accent-emerald {
  --accent-color: #10b981;
  --accent-fg: #052e16;
  --hl-bg: rgba(16, 185, 129, 0.25);
}

.accent-amber {
  --accent-color: #f59e0b;
  --accent-fg: #1c1917;
  --hl-bg: rgba(245, 158, 11, 0.28);
}

.accent-cobalt {
  --accent-color: #3b82f6;
  --accent-fg: #ffffff;
  --hl-bg: rgba(59, 130, 246, 0.25);
}

.accent-crimson {
  --accent-color: #ef4444;
  --accent-fg: #ffffff;
  --hl-bg: rgba(239, 68, 68, 0.25);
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
  background: rgba(14, 165, 233, 0.22);
  border-color: rgba(14, 165, 233, 0.85);
  color: #38bdf8;
  font-family: 'JetBrains Mono', monospace;
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.safe-top {
  height: 220px;
  border-bottom: 3px dashed rgba(14, 165, 233, 0.85);
}

.safe-bottom {
  height: 260px;
  border-top: 3px dashed rgba(14, 165, 233, 0.85);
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

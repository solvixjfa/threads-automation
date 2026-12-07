<template>
  <div v-if="accountStore.activeAccount" @click="closeAllDropdowns">
    <!-- FLOATING BUBBLE TRIGGER (Shadcn Monochrome + SVG + Motion) -->
    <button
      type="button"
      @click.stop="openDrawer"
      class="group fixed bottom-20 right-4 md:bottom-6 md:right-6 z-40 inline-flex items-center gap-2.5 pl-3.5 pr-4 py-2.5 rounded-full border border-zinc-800 dark:border-zinc-200 bg-zinc-950 text-white dark:bg-zinc-50 dark:text-zinc-950 shadow-[0_8px_30px_rgb(0,0,0,0.22)] hover:shadow-[0_12px_36px_rgb(0,0,0,0.32)] hover:-translate-y-0.5 active:translate-y-0 transition-all duration-200 ease-out"
      aria-label="Buka Ixiera AI Agent"
    >
      <!-- Animated Spark / AI Vector Icon -->
      <span class="relative flex items-center justify-center w-5 h-5 rounded-full bg-white/10 dark:bg-black/10">
        <svg
          class="w-3.5 h-3.5 transition-transform duration-300 group-hover:rotate-12"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1M5.6 18.4l2.1-2.1m8.6-8.6 2.1-2.1" />
          <circle cx="12" cy="12" r="2.5" />
        </svg>
        <span
          v-if="configForm.is_active"
          class="absolute -top-0.5 -right-0.5 flex h-2 w-2"
        >
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-white dark:bg-zinc-950 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2 w-2 bg-white dark:bg-zinc-950"></span>
        </span>
      </span>

      <span class="text-xs font-semibold tracking-tight">AI Agent</span>

      <span
        v-if="runningJob"
        class="inline-flex items-center gap-1 text-[10px] font-mono font-semibold px-2 py-0.5 rounded-full bg-white/15 dark:bg-black/10"
      >
        <svg class="w-2.5 h-2.5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <path d="M21 12a9 9 0 1 1-6.219-8.56" />
        </svg>
        {{ runningJob.total_generated }}/{{ runningJob.total_requested }}
      </span>
    </button>

    <!-- BACKDROP TRANSITION -->
    <Transition name="fade-backdrop">
      <div
        v-if="isOpen"
        @click="isOpen = false"
        class="fixed inset-0 z-50 bg-black/60 backdrop-blur-[2px]"
      ></div>
    </Transition>

    <!-- SLIDE-OVER DRAWER TRANSITION -->
    <Transition name="slide-drawer">
      <div
        v-if="isOpen"
        @click.stop="closeAllDropdowns"
        class="fixed inset-y-0 right-0 z-50 w-full max-w-md theme-bg theme-text border-l theme-border shadow-2xl flex flex-col"
      >
        <!-- HEADER -->
        <div class="px-5 py-4 border-b theme-border flex items-center justify-between theme-bg-sec">
          <div class="space-y-0.5">
            <div class="flex items-center gap-2">
              <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="11" width="18" height="10" rx="2" />
                <circle cx="12" cy="5" r="2" />
                <path d="M12 7v4" />
                <line x1="8" y1="16" x2="8" y2="16" />
                <line x1="16" y1="16" x2="16" y2="16" />
              </svg>
              <h2 class="text-sm font-semibold tracking-tight">Ixiera AI Agent</h2>
              <span
                class="inline-flex items-center gap-1.5 text-[10px] font-semibold tracking-wider uppercase px-2 py-0.5 rounded-md border theme-border"
                :class="configForm.is_active ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950' : 'theme-text-muted'"
              >
                <span
                  class="w-1.5 h-1.5 rounded-full"
                  :class="configForm.is_active ? 'bg-white dark:bg-zinc-950 animate-pulse' : 'bg-zinc-400'"
                ></span>
                {{ configForm.is_active ? 'Autopilot' : 'Manual' }}
              </span>
            </div>
            <p class="text-[11px] theme-text-muted flex items-center gap-1.5">
              <span>@{{ accountStore.activeAccount.username || 'account' }}</span>
              <span>·</span>
              <span class="font-mono font-semibold theme-text">{{ formatTokens(tokenBalance) }} tokens</span>
            </p>
          </div>

          <button
            type="button"
            @click="isOpen = false"
            class="w-8 h-8 rounded-md border theme-border inline-flex items-center justify-center theme-text-muted hover:theme-text hover:bg-zinc-500/10 transition-colors"
            aria-label="Tutup panel"
          >
            <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M18 6 6 18M6 6l12 12" />
            </svg>
          </button>
        </div>

        <!-- SHADCN SEGMENTED TABS -->
        <div class="px-5 pt-3 pb-2 border-b theme-border">
          <div class="grid grid-cols-4 p-1 rounded-lg border theme-border theme-bg-sec">
            <button
              v-for="t in tabs"
              :key="t.id"
              type="button"
              @click="activeTab = t.id"
              class="py-1.5 text-xs font-medium rounded-md transition-all duration-150"
              :class="
                activeTab === t.id
                  ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 shadow-xs font-semibold'
                  : 'theme-text-muted hover:theme-text'
              "
            >
              {{ t.label }}
            </button>
          </div>
        </div>

        <!-- STATUS ALERT BANNER -->
        <Transition name="fade-alert">
          <div
            v-if="banner.text"
            class="mx-5 mt-3 px-3.5 py-2.5 rounded-lg border text-xs flex items-start justify-between gap-2.5"
            :class="
              banner.type === 'error'
                ? 'border-zinc-900 dark:border-zinc-100 bg-zinc-950 text-white dark:bg-zinc-100 dark:text-zinc-950'
                : 'theme-border theme-bg-sec theme-text'
            "
          >
            <div class="flex items-start gap-2">
              <svg class="w-4 h-4 shrink-0 mt-0.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10" />
                <line x1="12" y1="8" x2="12" y2="12" />
                <line x1="12" y1="16" x2="12.01" y2="16" />
              </svg>
              <span class="leading-relaxed break-words">{{ banner.text }}</span>
            </div>
            <button type="button" @click="banner.text = ''" class="opacity-70 hover:opacity-100">
              <svg class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6 6 18M6 6l12 12" />
              </svg>
            </button>
          </div>
        </Transition>

        <!-- CONTENT BODY -->
        <div class="flex-1 overflow-y-auto p-5 space-y-4">
          <!-- ==================== TAB 1: BULK GENERATE ==================== -->
          <div v-if="activeTab === 'bulk'" class="space-y-4">
            <div class="space-y-1.5">
              <label class="text-xs font-medium block">Topik atau Ide Utama</label>
              <textarea
                v-model="bulkForm.topic"
                rows="3"
                placeholder="Contoh: Tips membangun personal branding di Threads untuk solo founder dan kreator..."
                class="w-full rounded-lg border theme-border theme-bg-sec px-3 py-2 text-xs leading-relaxed placeholder:opacity-50 focus:outline-none focus:ring-1 focus:ring-zinc-900 dark:focus:ring-zinc-100 transition"
              ></textarea>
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
                class="p-3 rounded-lg border theme-border theme-bg-sec space-y-1"
              >
                <div class="text-[10px] font-mono theme-text-muted">{{ formatDate(item.scheduled_for) }}</div>
                <p class="text-xs whitespace-pre-wrap leading-relaxed">{{ item.text }}</p>
              </div>
            </div>
          </div>

          <!-- ==================== TAB 2: AUTOPILOT & BOT ==================== -->
          <div v-else-if="activeTab === 'autopilot'" class="space-y-4">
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
                  :disabled="!configForm.telegram_bot_token || !configForm.telegram_chat_id"
                  class="text-xs font-semibold underline underline-offset-4 disabled:opacity-40"
                >
                  Tes Kirim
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

          <!-- ==================== TAB 3: RIWAYAT (5 TERBARU + LOAD MORE) ==================== -->
          <div v-else class="space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-semibold">
                Riwayat Aktivitas ({{ Math.min(visibleLogsCount, logs.length) }}/{{ logs.length }})
              </span>
              <button
                type="button"
                @click="refreshLogs"
                class="inline-flex items-center gap-1 text-[11px] font-medium theme-text-muted hover:theme-text transition"
              >
                <svg class="w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" />
                  <path d="M3 3v5h5" />
                  <path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16" />
                  <path d="M16 16h5v5" />
                </svg>
                <span>Refresh</span>
              </button>
            </div>

            <div v-if="logs.length === 0" class="py-12 text-center text-xs theme-text-muted border border-dashed theme-border rounded-lg">
              Belum ada aktivitas AI Agent untuk akun ini.
            </div>

            <div
              v-for="log in displayedLogs"
              :key="log.id"
              class="p-3.5 rounded-lg border theme-border theme-bg-sec space-y-1.5 transition-all"
            >
              <div class="flex items-center justify-between text-[10px] font-mono theme-text-muted">
                <span class="uppercase px-1.5 py-0.5 rounded border theme-border">{{ log.action_type }}</span>
                <span>{{ formatDate(log.created_at) }}</span>
              </div>
              <p class="text-xs font-medium leading-relaxed">{{ log.summary }}</p>
              <div class="flex items-center justify-between text-[10px] font-mono theme-text-muted pt-0.5">
                <span>-{{ formatTokens(log.tokens_used) }} tokens</span>
                <span>Telegram: {{ log.telegram_sent ? 'Terkirim' : 'Off' }}</span>
              </div>
            </div>

            <!-- LOAD MORE BUTTON -->
            <button
              v-if="visibleLogsCount < logs.length"
              type="button"
              @click="visibleLogsCount += 5"
              class="w-full py-2 rounded-lg border theme-border theme-bg-sec text-xs font-medium hover:bg-zinc-500/10 transition"
            >
              Muat 5 Lagi ({{ logs.length - visibleLogsCount }} tersisa)
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAccountStore } from '../stores/accounts'

const API_ROOT = import.meta.env.VITE_API_URL || 'https://api.ixiera.online'
const API_BASE = `${API_ROOT}/api/v1/agent`
const RAG_API_BASE = `${API_ROOT}/api/v1/rag`
const { locale: i18nLocale } = useI18n()
const $locale = computed(() => i18nLocale.value)
const accountStore = useAccountStore()

const isOpen = ref(false)
const activeTab = ref<'bulk' | 'autopilot' | 'logs'>('bulk')
const openDropdown = ref<string | null>(null)
const visibleLogsCount = ref(5)

const tabs = [
  { id: 'bulk' as const, label: 'Bulk 5-100' },
  { id: 'autopilot' as const, label: 'Autopilot & Bot' },
  { id: 'logs' as const, label: 'Riwayat' },
  { id: 'chat' as const, label: 'Asisten Chat' },
]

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
const displayedLogs = computed(() => logs.value.slice(0, visibleLogsCount.value))
const selectedScheduleLabel = computed(
  () => scheduleOptions.find((o) => o.value === bulkForm.schedule_mode)?.label || '15 Post / Hari'
)
const selectedToneLabel = computed(
  () => toneOptions.find((t) => t.value === bulkForm.tone)?.label || 'Educational & Insight'
)

function toggleDropdown(name: string) {
  openDropdown.value = openDropdown.value === name ? null : name
}

function closeAllDropdowns() {
  openDropdown.value = null
}

async function selectProvider(prov: string, target: 'bulk' | 'config') {
  openDropdown.value = null
  if (target === 'bulk') {
    bulkForm.provider = prov
    bulkForm.model_name = ''
  } else {
    configForm.provider = prov
    configForm.model_name = ''
  }
  await fetchProviderModels(prov, target)
}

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

async function refreshLogs() {
  visibleLogsCount.value = 5
  await loadAgentState()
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
  visibleLogsCount.value = 5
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
        `Terjadwal ${data.scheduled_count} post (-${formatTokens(data.tokens_used)} tokens).`,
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
      showBanner('Pengaturan tersimpan dan webhook Telegram 2-arah aktif.', 'info')
    } else if (configForm.telegram_bot_token && !data.webhook_connected) {
      showBanner(`Tersimpan, namun webhook Telegram gagal: ${data.webhook_detail}`, 'error')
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
    showBanner(data.message || 'Pesan tes terkirim.', 'info')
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

const ASSISTANT_API = `${import.meta.env.VITE_API_URL || 'https://api.ixiera.online'}/api/v1/assistant`
const assistantSending = ref(false)
const executingActionMsgId = ref<string | null>(null)
const assistantMode = ref<'hemat' | 'seimbang' | 'maksimal'>('seimbang')
const activeAssistantSessionId = ref<string | null>(null)
const assistantMessages = ref<any[]>([])

async function loadAssistantChat() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${ASSISTANT_API}/context/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    if (!activeAssistantSessionId.value && data.active_session_id) {
      activeAssistantSessionId.value = data.active_session_id
    }
    if (Array.isArray(data.messages)) {
      assistantMessages.value = data.messages
    }
  } catch {
    // silent
  }
}

async function createAssistantSession() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  const res = await fetch(`${ASSISTANT_API}/sessions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ account_id: accId }),
  })
  if (res.ok) {
    const data = await res.json()
    activeAssistantSessionId.value = data.session?.id || null
    assistantMessages.value = []
  }
}

async function sendAssistantMessage(text: string) {
  const accId = accountStore.activeAccountId
  if (!accId || !text.trim()) return
  assistantSending.value = true
  assistantMessages.value.push({
    id: `tmp-${Date.now()}`,
    role: 'user',
    content: text,
    action_status: 'none',
    tokens_used: 0,
  })
  try {
    const res = await fetch(`${ASSISTANT_API}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        session_id: activeAssistantSessionId.value,
        message: text,
        mode: assistantMode.value,
        provider: bulkForm.value.ai_provider || undefined,
        model_name: bulkForm.value.model_name || undefined,
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      feedbackMsg.value = data.detail || 'Gagal mengirim pesan ke asisten.'
      return
    }
    activeAssistantSessionId.value = data.session_id
    if (data.message) assistantMessages.value.push(data.message)
    if (typeof data.remaining_tokens === 'number' && accountStore.activeAccount) {
      accountStore.activeAccount.credit_balance = data.remaining_tokens
    }
  } catch (e: any) {
    feedbackMsg.value = e.message || 'Kesalahan jaringan.'
  } finally {
    assistantSending.value = false
  }
}

async function handleExecuteAction(ev: { messageId: string; action: any }) {
  const accId = accountStore.activeAccountId
  if (!accId) return
  executingActionMsgId.value = ev.messageId
  try {
    const res = await fetch(`${ASSISTANT_API}/action/execute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        message_id: ev.messageId,
        action_type: ev.action.type,
        payload: ev.action.payload || {},
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      feedbackMsg.value = data.detail || 'Gagal menjalankan aksi.'
      return
    }
    const target = assistantMessages.value.find((m) => m.id === ev.messageId)
    if (target) target.action_status = 'executed'
    feedbackMsg.value = data.message || 'Aksi berhasil dijalankan.'
    if (typeof data.remaining_tokens === 'number' && accountStore.activeAccount) {
      accountStore.activeAccount.credit_balance = data.remaining_tokens
    }
    await fetchLogs()
  } catch (e: any) {
    feedbackMsg.value = e.message || 'Gagal mengeksekusi aksi.'
  } finally {
    executingActionMsgId.value = null
  }
}

async function handleCancelAction(messageId: string) {
  const accId = accountStore.activeAccountId
  if (!accId) return
  await fetch(`${ASSISTANT_API}/action/cancel`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ account_id: accId, message_id: messageId }),
  })
  const target = assistantMessages.value.find((m) => m.id === messageId)
  if (target) target.action_status = 'cancelled'
}

watch(activeTab, (tab) => {
  if (tab === 'chat') {
    loadAssistantChat()
  }
})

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

<template>
  <div class="min-h-screen theme-bg theme-text font-sans selection:bg-black selection:text-white dark:selection:bg-white dark:selection:text-black">

    <!-- NAVBAR -->
    <nav class="fixed top-0 inset-x-0 z-50 border-b theme-border bg-[var(--bg-primary)]/85 backdrop-blur-md">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <RouterLink to="/" class="flex items-center gap-2.5 group">
            <div class="w-8 h-8 flex items-center justify-center rounded-lg text-xs font-black tracking-tighter bg-black text-white dark:bg-white dark:text-black transition-transform group-hover:scale-105">
              IX
            </div>
            <span class="font-bold text-lg tracking-tight">Ixiera</span>
          </RouterLink>

          <div class="hidden md:flex items-center space-x-8">
            <a href="#fitur" class="text-sm font-medium theme-text-sec hover:theme-text transition-colors">{{ $t('landing.nav.features') }}</a>
            <a href="#contoh-nyata" class="text-sm font-medium theme-text-sec hover:theme-text transition-colors">{{ $t('landing.hero.cta_secondary') }}</a>
            <a href="#cara-kerja" class="text-sm font-medium theme-text-sec hover:theme-text transition-colors">{{ $t('landing.nav.how_it_works') }}</a>
            <a href="#faq" class="text-sm font-medium theme-text-sec hover:theme-text transition-colors">{{ $t('landing.nav.faq') }}</a>
          </div>

          <div class="hidden md:flex items-center space-x-3">
            <button @click="toggleTheme" aria-label="Toggle theme" class="p-2 rounded-lg theme-text-sec hover:theme-text hover:bg-[var(--bg-hover)] transition">
              <Sun v-if="theme === 'dark'" class="w-4 h-4" />
              <Moon v-else class="w-4 h-4" />
            </button>
            <div class="flex items-center bg-[var(--bg-secondary)] rounded-lg p-0.5 border theme-border">
              <button @click="changeLang('id')" :class="locale === 'id' ? 'theme-text font-bold bg-[var(--bg-elevated)] shadow-sm' : 'theme-text-muted'" class="px-2 py-1 text-xs rounded-md transition-all">ID</button>
              <button @click="changeLang('en')" :class="locale === 'en' ? 'theme-text font-bold bg-[var(--bg-elevated)] shadow-sm' : 'theme-text-muted'" class="px-2 py-1 text-xs rounded-md transition-all">EN</button>
            </div>
            <RouterLink to="/login" class="px-3 py-2 text-sm font-medium theme-text-sec hover:theme-text transition-colors">
              {{ $t('landing.nav.login') }}
            </RouterLink>
            <RouterLink to="/login" class="btn btn-primary rounded-full px-5 text-xs font-semibold">
              {{ $t('landing.nav.start_free') }}
            </RouterLink>
          </div>

          <div class="flex md:hidden items-center gap-1.5">
            <button @click="toggleTheme" aria-label="Toggle theme" class="p-2 rounded-lg theme-text-sec hover:theme-text transition">
              <Sun v-if="theme === 'dark'" class="w-4 h-4" />
              <Moon v-else class="w-4 h-4" />
            </button>
            <div class="flex items-center bg-[var(--bg-secondary)] rounded-lg p-0.5 border theme-border">
              <button @click="changeLang('id')" :class="locale === 'id' ? 'theme-text font-bold bg-[var(--bg-elevated)] shadow-sm' : 'theme-text-muted'" class="px-2 py-1 text-[10px] rounded transition-all">ID</button>
              <button @click="changeLang('en')" :class="locale === 'en' ? 'theme-text font-bold bg-[var(--bg-elevated)] shadow-sm' : 'theme-text-muted'" class="px-2 py-1 text-[10px] rounded transition-all">EN</button>
            </div>
            <button @click="mobileMenuOpen = !mobileMenuOpen" aria-label="Menu" class="theme-text-sec hover:theme-text p-2">
              <Menu v-if="!mobileMenuOpen" class="w-5 h-5" />
              <X v-else class="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>

      <!-- Mobile Menu -->
      <div v-if="mobileMenuOpen" class="md:hidden border-t theme-border bg-[var(--bg-primary)]/95 backdrop-blur-md">
        <div class="px-4 pt-3 pb-5 space-y-1">
          <a href="#fitur" @click="mobileMenuOpen = false" class="block px-3 py-2.5 rounded-lg text-sm font-medium theme-text-sec hover:theme-text hover:bg-[var(--bg-hover)]">{{ $t('landing.nav.features') }}</a>
          <a href="#contoh-nyata" @click="mobileMenuOpen = false" class="block px-3 py-2.5 rounded-lg text-sm font-medium theme-text-sec hover:theme-text hover:bg-[var(--bg-hover)]">{{ $t('landing.hero.cta_secondary') }}</a>
          <a href="#cara-kerja" @click="mobileMenuOpen = false" class="block px-3 py-2.5 rounded-lg text-sm font-medium theme-text-sec hover:theme-text hover:bg-[var(--bg-hover)]">{{ $t('landing.nav.how_it_works') }}</a>
          <a href="#faq" @click="mobileMenuOpen = false" class="block px-3 py-2.5 rounded-lg text-sm font-medium theme-text-sec hover:theme-text hover:bg-[var(--bg-hover)]">{{ $t('landing.nav.faq') }}</a>
          <div class="pt-3 border-t theme-border mt-2 grid grid-cols-2 gap-2">
            <RouterLink to="/login" @click="mobileMenuOpen = false" class="btn btn-secondary w-full justify-center">{{ $t('landing.nav.login') }}</RouterLink>
            <RouterLink to="/login" @click="mobileMenuOpen = false" class="btn btn-primary w-full justify-center">{{ $t('landing.nav.start_free') }}</RouterLink>
          </div>
        </div>
      </div>
    </nav>

    <!-- HERO WITH ARCHITECTURAL GRID + INTERACTIVE SHOWCASE -->
    <section class="relative pt-28 pb-20 lg:pt-36 lg:pb-28 px-4 sm:px-6 lg:px-8 overflow-hidden">
      <!-- Subtle Architectural Grid -->
      <div
        class="pointer-events-none absolute inset-0 opacity-[0.45] dark:opacity-[0.22]"
        style="
          background-image: linear-gradient(to right, var(--border) 1px, transparent 1px), linear-gradient(to bottom, var(--border) 1px, transparent 1px);
          background-size: 44px 44px;
          mask-image: radial-gradient(ellipse 75% 60% at 50% 25%, #000 40%, transparent 100%);
          -webkit-mask-image: radial-gradient(ellipse 75% 60% at 50% 25%, #000 40%, transparent 100%);
        "
      ></div>

      <div class="max-w-5xl mx-auto relative z-10 text-center">
        <!-- Pill Badge -->
        <div class="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border theme-border bg-[var(--bg-elevated)] shadow-sm text-xs font-medium theme-text-sec mb-7">
          <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>{{ $t('landing.hero.badge') }}</span>
        </div>

        <!-- Headline -->
        <h1 class="text-4xl sm:text-6xl lg:text-[68px] font-extrabold tracking-tighter leading-[1.06] max-w-4xl mx-auto">
          {{ $t('landing.hero.title_1') }}
          <span class="block mt-1 sm:mt-2 relative inline-block">
            <span class="relative z-10">{{ $t('landing.hero.title_2') }}</span>
            <span class="absolute left-0 right-0 bottom-1 sm:bottom-2 h-3 sm:h-4 bg-black/10 dark:bg-white/15 -z-0 rounded-sm"></span>
          </span>
        </h1>

        <!-- Subtitle -->
        <p class="mt-6 text-base sm:text-xl theme-text-sec max-w-2xl mx-auto leading-relaxed font-normal">
          {{ $t('landing.hero.subtitle') }}
        </p>

        <!-- Primary & Secondary CTA -->
        <div class="mt-9 flex flex-col sm:flex-row gap-3.5 justify-center items-center">
          <RouterLink to="/login" class="btn btn-primary btn-lg w-full sm:w-auto px-8 rounded-xl shadow-lg">
            <span>{{ $t('landing.hero.cta_primary') }}</span>
            <ArrowRight class="w-4 h-4" />
          </RouterLink>
          <a href="#contoh-nyata" class="btn btn-secondary btn-lg w-full sm:w-auto px-8 rounded-xl">
            {{ $t('landing.hero.cta_secondary') }}
          </a>
        </div>

        <!-- Trust Bullets -->
        <div class="mt-8 flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-xs theme-text-muted">
          <span class="flex items-center gap-1.5"><CheckCircle class="w-3.5 h-3.5 theme-text shrink-0" /> {{ $t('landing.hero.trust_1') }}</span>
          <span class="flex items-center gap-1.5"><CheckCircle class="w-3.5 h-3.5 theme-text shrink-0" /> {{ $t('landing.hero.trust_2') }}</span>
          <span class="flex items-center gap-1.5"><CheckCircle class="w-3.5 h-3.5 theme-text shrink-0" /> {{ $t('landing.hero.trust_3') }}</span>
        </div>

        <!-- INTERACTIVE PRODUCT PREVIEW WINDOW -->
        <div class="mt-14 max-w-3xl mx-auto text-left">
          <div class="rounded-2xl border theme-border bg-[var(--bg-elevated)] overflow-hidden" style="box-shadow: var(--shadow-elevated);">
            <!-- Window Top Bar -->
            <div class="px-4 py-3 border-b theme-border bg-[var(--bg-secondary)] flex flex-wrap items-center justify-between gap-3">
              <div class="flex items-center gap-1.5">
                <span class="w-2.5 h-2.5 rounded-full bg-neutral-300 dark:bg-neutral-700"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-neutral-300 dark:bg-neutral-700"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-neutral-300 dark:bg-neutral-700"></span>
                <span class="ml-2 text-[11px] font-mono theme-text-muted hidden sm:inline">app.ixiera.online</span>
              </div>

              <!-- Interactive Tabs -->
              <div class="flex items-center gap-1 bg-[var(--bg-primary)] p-1 rounded-lg border theme-border">
                <button
                  @click="activePreview = 'insight'"
                  :class="activePreview === 'insight' ? 'bg-black text-white dark:bg-white dark:text-black font-semibold' : 'theme-text-sec hover:theme-text'"
                  class="px-2.5 py-1 rounded-md text-[11px] transition-all flex items-center gap-1.5"
                >
                  <Star class="w-3 h-3" />
                  <span>Insight</span>
                </button>
                <button
                  @click="activePreview = 'reply'"
                  :class="activePreview === 'reply' ? 'bg-black text-white dark:bg-white dark:text-black font-semibold' : 'theme-text-sec hover:theme-text'"
                  class="px-2.5 py-1 rounded-md text-[11px] transition-all flex items-center gap-1.5"
                >
                  <MessageCircle class="w-3 h-3" />
                  <span>Auto-Reply</span>
                </button>
                <button
                  @click="activePreview = 'repurpose'"
                  :class="activePreview === 'repurpose' ? 'bg-black text-white dark:bg-white dark:text-black font-semibold' : 'theme-text-sec hover:theme-text'"
                  class="px-2.5 py-1 rounded-md text-[11px] transition-all flex items-center gap-1.5"
                >
                  <RotateCcw class="w-3 h-3" />
                  <span>Repurpose</span>
                </button>
              </div>
            </div>

            <!-- Window Body -->
            <div class="p-5 sm:p-7 min-h-[190px] flex flex-col justify-between bg-[var(--bg-elevated)]">
              <div v-if="activePreview === 'insight'" class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">{{ $t('landing.examples.insight_title') }}</span>
                  <span class="badge badge-success">LIVE ENGINE</span>
                </div>
                <p class="text-sm sm:text-base leading-relaxed theme-text">{{ $t('landing.examples.insight_desc') }}</p>
              </div>

              <div v-else-if="activePreview === 'reply'" class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">{{ $t('landing.examples.reply_title') }}</span>
                  <span class="badge badge-default">KNOWLEDGE SYNCED</span>
                </div>
                <div class="space-y-2.5">
                  <div class="p-3 rounded-xl bg-[var(--bg-secondary)] border theme-border text-xs sm:text-sm theme-text-sec">
                    {{ $t('landing.examples.reply_incoming') }}
                  </div>
                  <div class="p-3 rounded-xl border border-black/20 dark:border-white/20 bg-[var(--bg-primary)] text-xs sm:text-sm font-medium theme-text">
                    {{ $t('landing.examples.reply_outgoing') }}
                  </div>
                </div>
              </div>

              <div v-else class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">{{ $t('landing.examples.repurpose_title') }}</span>
                  <span class="badge badge-accent">1-CLICK THREAD</span>
                </div>
                <p class="text-sm sm:text-base leading-relaxed theme-text">{{ $t('landing.examples.repurpose_desc') }}</p>
              </div>

              <div class="mt-5 pt-3 border-t theme-border flex items-center justify-between text-[11px] theme-text-muted">
                <span>{{ $t('landing.examples.label') }}</span>
                <RouterLink to="/login" class="font-semibold theme-text hover:underline inline-flex items-center gap-1">
                  {{ $t('landing.nav.start_free') }} <ArrowRight class="w-3 h-3" />
                </RouterLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- MASALAH -->
    <section class="py-20 border-t theme-border bg-[var(--bg-secondary)]">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center max-w-2xl mx-auto mb-14">
          <p class="text-[11px] font-mono uppercase tracking-widest theme-text-muted mb-2">THE BOTTLENECK</p>
          <h2 class="text-3xl sm:text-4xl font-bold tracking-tight">{{ $t('landing.problems.title') }}</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div class="card p-6 sm:p-7 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-5">
                <span class="text-xs font-mono theme-text-muted">01</span>
                <div class="w-8 h-8 rounded-lg border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <X class="w-4 h-4 theme-text-sec" />
                </div>
              </div>
              <h3 class="text-base font-bold mb-2">{{ $t('landing.problems.p1_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.problems.p1_desc') }}</p>
            </div>
          </div>

          <div class="card p-6 sm:p-7 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-5">
                <span class="text-xs font-mono theme-text-muted">02</span>
                <div class="w-8 h-8 rounded-lg border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <X class="w-4 h-4 theme-text-sec" />
                </div>
              </div>
              <h3 class="text-base font-bold mb-2">{{ $t('landing.problems.p2_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.problems.p2_desc') }}</p>
            </div>
          </div>

          <div class="card p-6 sm:p-7 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-5">
                <span class="text-xs font-mono theme-text-muted">03</span>
                <div class="w-8 h-8 rounded-lg border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <X class="w-4 h-4 theme-text-sec" />
                </div>
              </div>
              <h3 class="text-base font-bold mb-2">{{ $t('landing.problems.p3_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.problems.p3_desc') }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- FITUR (ASYMMETRIC BENTO GRID) -->
    <section id="fitur" class="py-24 border-t theme-border">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center max-w-2xl mx-auto mb-14">
          <p class="text-[11px] font-mono uppercase tracking-widest theme-text-muted mb-2">CAPABILITIES</p>
          <h2 class="text-3xl sm:text-4xl font-bold tracking-tight">{{ $t('landing.features.title') }}</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-12 gap-5">
          <!-- Feature 1 (Wide) -->
          <div class="md:col-span-7 card card-hover p-7 sm:p-8 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-6">
                <div class="w-10 h-10 rounded-xl border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <PenTool class="w-5 h-5" />
                </div>
                <span class="text-[11px] font-mono theme-text-muted">01 / COMPOSER</span>
              </div>
              <h3 class="text-xl font-bold mb-2.5">{{ $t('landing.features.f1_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.features.f1_desc') }}</p>
            </div>
          </div>

          <!-- Feature 2 (Compact) -->
          <div class="md:col-span-5 card card-hover p-7 sm:p-8 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-6">
                <div class="w-10 h-10 rounded-xl border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <MessageCircle class="w-5 h-5" />
                </div>
                <span class="text-[11px] font-mono theme-text-muted">02 / AUTO-REPLY</span>
              </div>
              <h3 class="text-xl font-bold mb-2.5">{{ $t('landing.features.f2_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.features.f2_desc') }}</p>
            </div>
          </div>

          <!-- Feature 3 (Compact) -->
          <div class="md:col-span-5 card card-hover p-7 sm:p-8 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-6">
                <div class="w-10 h-10 rounded-xl border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <BarChart3 class="w-5 h-5" />
                </div>
                <span class="text-[11px] font-mono theme-text-muted">03 / ANALYTICS</span>
              </div>
              <h3 class="text-xl font-bold mb-2.5">{{ $t('landing.features.f3_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.features.f3_desc') }}</p>
            </div>
          </div>

          <!-- Feature 4 (Wide) -->
          <div class="md:col-span-7 card card-hover p-7 sm:p-8 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between mb-6">
                <div class="w-10 h-10 rounded-xl border theme-border bg-[var(--bg-secondary)] flex items-center justify-center">
                  <RotateCcw class="w-5 h-5" />
                </div>
                <span class="text-[11px] font-mono theme-text-muted">04 / REPURPOSE</span>
              </div>
              <h3 class="text-xl font-bold mb-2.5">{{ $t('landing.features.f4_title') }}</h3>
              <p class="theme-text-sec text-sm leading-relaxed">{{ $t('landing.features.f4_desc') }}</p>
            </div>
          </div>
        </div>

        <!-- Secondary Feature Pills -->
        <div class="mt-10 flex flex-wrap justify-center gap-3 text-xs font-medium theme-text-sec">
          <span class="px-3.5 py-2 rounded-full border theme-border bg-[var(--bg-secondary)] flex items-center gap-2">
            <CheckCircle class="w-3.5 h-3.5 theme-text" /> {{ $t('landing.features.small_1') }}
          </span>
          <span class="px-3.5 py-2 rounded-full border theme-border bg-[var(--bg-secondary)] flex items-center gap-2">
            <CheckCircle class="w-3.5 h-3.5 theme-text" /> {{ $t('landing.features.small_2') }}
          </span>
          <span class="px-3.5 py-2 rounded-full border theme-border bg-[var(--bg-secondary)] flex items-center gap-2">
            <CheckCircle class="w-3.5 h-3.5 theme-text" /> {{ $t('landing.features.small_3') }}
          </span>
        </div>
      </div>
    </section>

    <!-- CONTOH NYATA -->
    <section id="contoh-nyata" class="py-24 border-t theme-border bg-[var(--bg-secondary)]">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center max-w-2xl mx-auto mb-14">
          <p class="text-[11px] font-mono uppercase tracking-widest theme-text-muted mb-2">REAL OUTPUT</p>
          <h2 class="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{{ $t('landing.examples.title') }}</h2>
          <p class="text-xs theme-text-muted">{{ $t('landing.examples.label') }}</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div class="card p-6 sm:p-7 space-y-4">
            <div class="flex items-center gap-2.5 pb-3 border-b theme-border">
              <div class="w-7 h-7 rounded-lg bg-[var(--bg-secondary)] border theme-border flex items-center justify-center">
                <Star class="w-3.5 h-3.5" />
              </div>
              <h3 class="font-bold text-xs uppercase tracking-wider">{{ $t('landing.examples.insight_title') }}</h3>
            </div>
            <p class="text-sm leading-relaxed theme-text-sec">{{ $t('landing.examples.insight_desc') }}</p>
          </div>

          <div class="card p-6 sm:p-7 space-y-4">
            <div class="flex items-center gap-2.5 pb-3 border-b theme-border">
              <div class="w-7 h-7 rounded-lg bg-[var(--bg-secondary)] border theme-border flex items-center justify-center">
                <MessageCircle class="w-3.5 h-3.5" />
              </div>
              <h3 class="font-bold text-xs uppercase tracking-wider">{{ $t('landing.examples.reply_title') }}</h3>
            </div>
            <div class="space-y-2.5">
              <p class="text-xs theme-text-sec p-3 rounded-xl bg-[var(--bg-secondary)] border theme-border">{{ $t('landing.examples.reply_incoming') }}</p>
              <p class="text-xs p-3 rounded-xl bg-[var(--bg-primary)] border border-black/20 dark:border-white/20 font-medium">{{ $t('landing.examples.reply_outgoing') }}</p>
            </div>
          </div>

          <div class="card p-6 sm:p-7 space-y-4">
            <div class="flex items-center gap-2.5 pb-3 border-b theme-border">
              <div class="w-7 h-7 rounded-lg bg-[var(--bg-secondary)] border theme-border flex items-center justify-center">
                <RotateCcw class="w-3.5 h-3.5" />
              </div>
              <h3 class="font-bold text-xs uppercase tracking-wider">{{ $t('landing.examples.repurpose_title') }}</h3>
            </div>
            <p class="text-sm leading-relaxed theme-text-sec">{{ $t('landing.examples.repurpose_desc') }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- CARA KERJA (CONNECTED TIMELINE) -->
    <section id="cara-kerja" class="py-24 border-t theme-border">
      <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center max-w-2xl mx-auto mb-16">
          <p class="text-[11px] font-mono uppercase tracking-widest theme-text-muted mb-2">WORKFLOW</p>
          <h2 class="text-3xl sm:text-4xl font-bold tracking-tight">{{ $t('landing.how.title') }}</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
          <!-- Connector line on desktop -->
          <div class="hidden md:block absolute top-7 left-[16%] right-[16%] h-px bg-[var(--border-strong)] z-0"></div>

          <div class="text-center relative z-10">
            <div class="w-14 h-14 mx-auto rounded-2xl flex items-center justify-center text-sm font-mono font-bold mb-5 border theme-border bg-[var(--bg-elevated)] shadow-sm">
              01
            </div>
            <h3 class="text-base font-bold mb-2">{{ $t('landing.how.s1_title') }}</h3>
            <p class="theme-text-sec text-sm leading-relaxed px-2">{{ $t('landing.how.s1_desc') }}</p>
          </div>

          <div class="text-center relative z-10">
            <div class="w-14 h-14 mx-auto rounded-2xl flex items-center justify-center text-sm font-mono font-bold mb-5 border theme-border bg-[var(--bg-elevated)] shadow-sm">
              02
            </div>
            <h3 class="text-base font-bold mb-2">{{ $t('landing.how.s2_title') }}</h3>
            <p class="theme-text-sec text-sm leading-relaxed px-2">{{ $t('landing.how.s2_desc') }}</p>
          </div>

          <div class="text-center relative z-10">
            <div class="w-14 h-14 mx-auto rounded-2xl flex items-center justify-center text-sm font-mono font-bold mb-5 border theme-border bg-[var(--bg-elevated)] shadow-sm">
              03
            </div>
            <h3 class="text-base font-bold mb-2">{{ $t('landing.how.s3_title') }}</h3>
            <p class="theme-text-sec text-sm leading-relaxed px-2">{{ $t('landing.how.s3_desc') }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- KEAMANAN -->
    <section class="py-16 bg-[var(--bg-secondary)] border-t theme-border">
      <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 class="text-xl sm:text-2xl font-bold text-center mb-10">{{ $t('landing.security.title') }}</h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div class="card p-5 flex items-start gap-3.5">
            <CheckCircle class="w-5 h-5 shrink-0 mt-0.5 theme-text" />
            <p class="text-sm theme-text-sec leading-relaxed">{{ $t('landing.security.s1') }}</p>
          </div>
          <div class="card p-5 flex items-start gap-3.5">
            <CheckCircle class="w-5 h-5 shrink-0 mt-0.5 theme-text" />
            <p class="text-sm theme-text-sec leading-relaxed">{{ $t('landing.security.s2') }}</p>
          </div>
          <div class="card p-5 flex items-start gap-3.5">
            <CheckCircle class="w-5 h-5 shrink-0 mt-0.5 theme-text" />
            <p class="text-sm theme-text-sec leading-relaxed">{{ $t('landing.security.s3') }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- BETA -->
    <section class="py-20 px-4 border-t theme-border">
      <div class="max-w-4xl mx-auto rounded-3xl border theme-border bg-[var(--bg-elevated)] p-8 sm:p-12 text-center space-y-5" style="box-shadow: var(--shadow-card);">
        <span class="badge badge-default">PUBLIC BETA</span>
        <h2 class="text-3xl sm:text-4xl font-bold tracking-tight">{{ $t('landing.beta.title') }}</h2>
        <p class="text-base sm:text-lg theme-text-sec max-w-xl mx-auto leading-relaxed">{{ $t('landing.beta.desc') }}</p>
        <div class="pt-2">
          <RouterLink to="/login" class="btn btn-primary btn-lg px-9 rounded-xl">
            {{ $t('landing.beta.cta') }}
            <ArrowRight class="w-4 h-4" />
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="py-24 border-t theme-border bg-[var(--bg-secondary)]">
      <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-12">
          <p class="text-[11px] font-mono uppercase tracking-widest theme-text-muted mb-2">FAQ</p>
          <h2 class="text-3xl font-bold tracking-tight">{{ $t('landing.faq.title') }}</h2>
        </div>
        <div class="space-y-3">
          <div v-for="i in 7" :key="i" class="card overflow-hidden transition-colors" :class="faqOpen === i ? 'border-[var(--border-strong)]' : ''">
            <button @click="faqOpen = faqOpen === i ? null : i" class="w-full px-5 sm:px-6 py-4 text-left flex justify-between items-center gap-4 font-semibold text-sm sm:text-base">
              <span>{{ $t('landing.faq.q' + i) }}</span>
              <span class="w-7 h-7 rounded-lg border theme-border bg-[var(--bg-secondary)] flex items-center justify-center shrink-0">
                <ChevronDown class="w-4 h-4 transition-transform duration-200" :class="{'rotate-180': faqOpen === i}" />
              </span>
            </button>
            <div v-if="faqOpen === i" class="px-5 sm:px-6 pb-5 pt-1 text-sm theme-text-sec leading-relaxed border-t theme-border">
              {{ $t('landing.faq.a' + i) }}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA PENUTUP -->
    <section class="py-24 text-center px-4 border-t theme-border relative overflow-hidden">
      <div class="max-w-3xl mx-auto space-y-7 relative z-10">
        <h2 class="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">{{ $t('landing.cta.title') }}</h2>
        <div>
          <RouterLink to="/login" class="btn btn-primary btn-lg px-10 rounded-xl shadow-lg">
            {{ $t('landing.cta.button') }}
            <ArrowRight class="w-5 h-5" />
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- FOOTER -->
    <footer class="py-12 border-t theme-border bg-[var(--bg-secondary)] text-center space-y-4 px-4">
      <div class="flex flex-wrap justify-center gap-6 text-xs font-medium theme-text-sec">
        <a href="mailto:support@ixiera.online" class="hover:theme-text transition">support@ixiera.online</a>
        <RouterLink to="/privacy" class="hover:theme-text transition">{{ $t('landing.footer.privacy') }}</RouterLink>
        <RouterLink to="/terms" class="hover:theme-text transition">{{ $t('landing.footer.terms') }}</RouterLink>
        <RouterLink to="/data-deletion" class="hover:theme-text transition">{{ $t('landing.footer.delete') }}</RouterLink>
      </div>
      <p class="text-xs font-medium theme-text">&copy; 2026 Ixiera.</p>
      <p class="text-[11px] theme-text-muted max-w-xl mx-auto leading-relaxed">{{ $t('landing.footer.copy') }}</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useTheme } from '../composables/useTheme'
import {
  Menu, X, ArrowRight, Sun, Moon, ChevronDown, CheckCircle,
  PenTool, MessageCircle, BarChart3, RotateCcw, Star
} from 'lucide-vue-next'

const mobileMenuOpen = ref(false)
const faqOpen = ref<number | null>(1)
const activePreview = ref<'insight' | 'reply' | 'repurpose'>('insight')
const { locale } = useI18n()
const { theme, toggle: toggleTheme } = useTheme()

function changeLang(lang: string) {
  locale.value = lang
  localStorage.setItem('app_lang', lang)
}
</script>

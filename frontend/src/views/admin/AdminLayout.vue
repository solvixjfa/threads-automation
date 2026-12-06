<template>
  <div class="min-h-[100dvh] flex theme-bg-sec theme-text" style="background-color: var(--bg-primary);">

    <!-- DESKTOP SIDEBAR -->
    <aside
      class="w-64 border-r theme-border theme-bg hidden md:flex flex-col shrink-0 h-[100dvh] sticky top-0"
      style="background-color: var(--bg-elevated);"
    >
      <div class="h-16 flex items-center justify-between px-6 border-b theme-border">
        <div>
          <span class="font-black text-base tracking-widest uppercase block leading-none">Ixiera<span class="text-[var(--accent)]">.</span></span>
          <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted mt-1 block">Admin & CRM</span>
        </div>
      </div>

      <nav class="flex-1 p-4 space-y-6 overflow-y-auto">
        <!-- GROUP 1: PLATFORM -->
        <div class="space-y-1">
          <div class="px-3 pb-1.5 text-[10px] font-bold uppercase tracking-widest theme-text-muted">
            Platform
          </div>
          <RouterLink
            to="/admin"
            exact-active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <BarChart3 class="w-4 h-4 shrink-0" />
            <span>Overview</span>
          </RouterLink>
          <RouterLink
            to="/admin/users"
            active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <Users class="w-4 h-4 shrink-0" />
            <span>Users & Plans</span>
          </RouterLink>
        </div>

        <!-- GROUP 2: SALES & CRM -->
        <div class="space-y-1">
          <div class="px-3 pb-1.5 text-[10px] font-bold uppercase tracking-widest theme-text-muted">
            Sales & Outreach CRM
          </div>
          <button
            type="button"
            @click="handlePipelineNavClick(false)"
            class="w-full flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl text-sm transition-colors"
            :class="route.path === '/admin/crm' ? 'theme-bg-sec font-bold theme-text border theme-border' : 'theme-text-muted hover:theme-text'"
          >
            <span class="flex items-center gap-3 min-w-0">
              <MessageSquare class="w-4 h-4 shrink-0" />
              <span class="truncate">Pipeline Leads</span>
            </span>
            <ChevronDown
              class="w-4 h-4 shrink-0 transition-transform duration-200"
              :class="crmDropdownOpen ? 'rotate-0' : '-rotate-90'"
            />
          </button>

          <div v-show="crmDropdownOpen" class="ml-5 pl-3 pr-1 py-1 space-y-1 border-l theme-border">
            <RouterLink
              v-for="pl in CRM_PLATFORMS"
              :key="pl.key"
              :to="pl.key === 'all' ? { path: '/admin/crm' } : { path: '/admin/crm', query: { platform: pl.key } }"
              class="flex items-center justify-between px-2.5 py-1.5 rounded-lg text-xs transition-colors"
              :class="isPlatformNavActive(pl.key)
                ? 'bg-[var(--accent)] text-[var(--accent-text)] font-bold'
                : 'theme-text-muted hover:theme-text hover:theme-bg-sec'"
            >
              <span>{{ pl.label }}</span>
            </RouterLink>
          </div>

          <RouterLink
            to="/admin/live-chat"
            active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <MessageCircle class="w-4 h-4 shrink-0" />
            <span>Live Chat</span>
          </RouterLink>
          <RouterLink
            to="/admin/email-leads"
            active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <Mail class="w-4 h-4 shrink-0" />
            <span>Email Leads</span>
          </RouterLink>
          <RouterLink
            to="/admin/templates"
            active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <FileText class="w-4 h-4 shrink-0" />
            <span>Outreach Templates</span>
          </RouterLink>
          <RouterLink
            to="/admin/analytics"
            active-class="theme-bg-sec font-bold theme-text border theme-border"
            class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
          >
            <TrendingUp class="w-4 h-4 shrink-0" />
            <span>Sales Analytics</span>
          </RouterLink>
        </div>
      </nav>

      <div class="p-4 border-t theme-border">
        <a
          v-if="isAdminSubdomain"
          href="https://app.ixiera.online/dashboard"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-bold theme-text-muted hover:theme-text transition-colors"
        >
          <ArrowLeft class="w-4 h-4 shrink-0" />
          <span>Kembali ke App Utama</span>
        </a>
        <RouterLink
          v-else
          to="/dashboard"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-bold theme-text-muted hover:theme-text transition-colors"
        >
          <ArrowLeft class="w-4 h-4 shrink-0" />
          <span>Kembali ke App</span>
        </RouterLink>
      </div>
    </aside>

    <!-- MOBILE DRAWER SIDEBAR -->
    <Teleport to="body">
      <div v-if="drawerOpen" class="fixed inset-0 z-[999] md:hidden flex">
        <!-- Solid Dark Backdrop -->
        <div
          @click="drawerOpen = false"
          class="fixed inset-0 bg-black/80 backdrop-blur-sm transition-opacity"
        ></div>

        <!-- Opaque Drawer Panel -->
        <aside
          class="relative w-72 max-w-[82vw] theme-bg theme-text border-r theme-border h-[100dvh] flex flex-col z-10 shadow-2xl"
          style="background-color: var(--bg-elevated);"
        >
          <div class="h-14 flex items-center justify-between px-5 border-b theme-border shrink-0">
            <div>
              <span class="font-black text-base tracking-widest uppercase block leading-none">Ixiera<span class="text-[var(--accent)]">.</span></span>
              <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted mt-0.5 block">Admin & CRM</span>
            </div>
            <button
              @click="drawerOpen = false"
              class="p-2 rounded-lg theme-bg-sec border theme-border theme-text"
              aria-label="Tutup menu"
            >
              <X class="w-4 h-4" />
            </button>
          </div>

          <nav class="flex-1 p-4 space-y-6 overflow-y-auto">
            <!-- GROUP 1: PLATFORM -->
            <div class="space-y-1.5">
              <div class="px-3 pb-1 text-[10px] font-bold uppercase tracking-widest theme-text-muted">
                Platform
              </div>
              <RouterLink
                to="/admin"
                @click="drawerOpen = false"
                exact-active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <BarChart3 class="w-4 h-4 shrink-0" />
                <span>Overview</span>
              </RouterLink>
              <RouterLink
                to="/admin/users"
                @click="drawerOpen = false"
                active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <Users class="w-4 h-4 shrink-0" />
                <span>Users & Plans</span>
              </RouterLink>
            </div>

            <!-- GROUP 2: SALES & CRM -->
            <div class="space-y-1.5">
              <div class="px-3 pb-1 text-[10px] font-bold uppercase tracking-widest theme-text-muted">
                Sales & Outreach CRM
              </div>
              <button
                type="button"
                @click="handlePipelineNavClick(true)"
                class="w-full flex items-center justify-between gap-2 px-3.5 py-3 rounded-xl text-sm transition-colors"
                :class="route.path === '/admin/crm' ? 'theme-bg-sec font-bold theme-text border theme-border' : 'theme-text-muted hover:theme-text'"
              >
                <span class="flex items-center gap-3 min-w-0">
                  <MessageSquare class="w-4 h-4 shrink-0" />
                  <span class="truncate">Pipeline Leads</span>
                </span>
                <ChevronDown
                  class="w-4 h-4 shrink-0 transition-transform duration-200"
                  :class="crmDropdownOpen ? 'rotate-0' : '-rotate-90'"
                />
              </button>

              <div v-show="crmDropdownOpen" class="ml-5 pl-3 pr-1 py-1 space-y-1 border-l theme-border">
                <RouterLink
                  v-for="pl in CRM_PLATFORMS"
                  :key="pl.key"
                  :to="pl.key === 'all' ? { path: '/admin/crm' } : { path: '/admin/crm', query: { platform: pl.key } }"
                  @click="drawerOpen = false"
                  class="block px-3 py-1.5 rounded-lg text-xs transition-colors"
                  :class="isPlatformNavActive(pl.key)
                    ? 'bg-[var(--accent)] text-[var(--accent-text)] font-bold'
                    : 'theme-text-muted hover:theme-text hover:theme-bg-sec'"
                >
                  {{ pl.label }}
                </RouterLink>
              </div>
              <RouterLink
                to="/admin/live-chat"
                @click="drawerOpen = false"
                active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <MessageCircle class="w-4 h-4 shrink-0" />
                <span>Live Chat</span>
              </RouterLink>
              <RouterLink
                to="/admin/email-leads"
                @click="drawerOpen = false"
                active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <Mail class="w-4 h-4 shrink-0" />
                <span>Email Leads</span>
              </RouterLink>
              <RouterLink
                to="/admin/templates"
                @click="drawerOpen = false"
                active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <FileText class="w-4 h-4 shrink-0" />
                <span>Outreach Templates</span>
              </RouterLink>
              <RouterLink
                to="/admin/analytics"
                @click="drawerOpen = false"
                active-class="theme-bg-sec font-bold theme-text border theme-border"
                class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm theme-text-muted hover:theme-text transition-colors"
              >
                <TrendingUp class="w-4 h-4 shrink-0" />
                <span>Sales Analytics</span>
              </RouterLink>
            </div>
          </nav>

          <div class="p-4 border-t theme-border shrink-0">
            <a
              v-if="isAdminSubdomain"
              href="https://app.ixiera.online/dashboard"
              class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-xs font-bold theme-text theme-bg-sec border theme-border"
            >
              <ArrowLeft class="w-4 h-4 shrink-0" />
              <span>Kembali ke App Utama</span>
            </a>
            <RouterLink
              v-else
              to="/dashboard"
              @click="drawerOpen = false"
              class="flex items-center gap-3 px-3.5 py-3 rounded-xl text-xs font-bold theme-text theme-bg-sec border theme-border"
            >
              <ArrowLeft class="w-4 h-4 shrink-0" />
              <span>Kembali ke App Utama</span>
            </RouterLink>
          </div>
        </aside>
      </div>
    </Teleport>

    <!-- MAIN CONTENT AREA -->
    <main class="flex-1 min-w-0 h-[100dvh] overflow-y-auto flex flex-col">

      <!-- SOLID MOBILE TOP BAR -->
      <header
        class="md:hidden border-b theme-border theme-bg sticky top-0 z-20 shrink-0"
        style="background-color: var(--bg-elevated);"
      >
        <div class="h-14 px-4 flex items-center justify-between gap-3">
          <div class="flex items-center gap-3 min-w-0">
            <button
              @click="drawerOpen = true"
              class="p-2 -ml-2 rounded-lg border theme-border theme-bg-sec theme-text active:scale-95 transition-transform"
              aria-label="Buka sidebar"
            >
              <Menu class="w-5 h-5" />
            </button>
            <div class="min-w-0">
              <div class="text-[10px] font-bold uppercase tracking-wider theme-text-muted leading-none">
                {{ currentGroupLabel }}
              </div>
              <div class="text-sm font-black truncate mt-0.5">
                {{ currentPageTitle }}
              </div>
            </div>
          </div>

          <RouterLink
            to="/dashboard"
            class="text-xs font-bold px-2.5 py-1.5 rounded-lg border theme-border theme-bg-sec theme-text shrink-0"
          >
            App
          </RouterLink>
        </div>

        <!-- NAVBAR PLATFORM SWITCHER (KHUSUS /admin/crm) -->
        <nav
          v-if="route.path === '/admin/crm'"
          class="px-3 pb-2.5 pt-0.5 flex items-center gap-1.5 overflow-x-auto"
          aria-label="Filter Platform CRM"
        >
          <RouterLink
            v-for="pl in CRM_PLATFORMS"
            :key="pl.key"
            :to="pl.key === 'all' ? { path: '/admin/crm' } : { path: '/admin/crm', query: { platform: pl.key } }"
            class="px-2.5 py-1 rounded-full text-[11px] font-bold whitespace-nowrap border transition-colors"
            :class="isPlatformNavActive(pl.key)
              ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
              : 'theme-bg-sec theme-border theme-text-muted hover:theme-text'"
          >
            {{ pl.shortLabel }}
          </RouterLink>
        </nav>
      </header>

      <div class="p-4 md:p-8 max-w-5xl w-full mx-auto pb-24 flex-1">
        <RouterView />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { RouterView, RouterLink, useRoute, useRouter } from 'vue-router'
import {
  BarChart3, Users, MessageSquare, MessageCircle, Mail, FileText,
  TrendingUp, ArrowLeft, Menu, X
} from 'lucide-vue-next'

const CRM_PLATFORMS = [
  { key: 'all', label: 'Semua Platform', shortLabel: 'Semua' },
  { key: 'threads', label: 'Threads', shortLabel: 'Threads' },
  { key: 'instagram', label: 'Instagram', shortLabel: 'Instagram' },
  { key: 'whatsapp', label: 'WhatsApp', shortLabel: 'WA' },
  { key: 'x', label: 'X / Twitter', shortLabel: 'X' },
  { key: 'tiktok', label: 'TikTok', shortLabel: 'TikTok' },
  { key: 'linkedin', label: 'LinkedIn', shortLabel: 'LinkedIn' },
]

const route = useRoute()
const drawerOpen = ref(false)

function isPlatformNavActive(key: string): boolean {
  if (route.path !== '/admin/crm') return false
  const q = String(route.query.platform || 'all').toLowerCase()
  return q === key
}

watch(() => route.fullPath, () => {
  drawerOpen.value = false
})

const currentGroupLabel = computed(() => {
  if (route.path.startsWith('/admin/email-leads') || route.path.startsWith('/admin/live-chat') || route.path.startsWith('/admin/crm') || route.path.startsWith('/admin/templates') || route.path.startsWith('/admin/analytics')) {
    return 'Sales & CRM'
  }
  return 'Admin Platform'
})

const currentPageTitle = computed(() => {
  if (route.path === '/admin/users') return 'Users & Plans'
  if (route.path === '/admin/email-leads') return 'Email Leads'
  if (route.path === '/admin/live-chat') return 'Live Chat'
  if (route.path === '/admin/crm') return 'Pipeline Leads'
  if (route.path === '/admin/templates') return 'Outreach Templates'
  if (route.path === '/admin/analytics') return 'Sales Analytics'
  return 'Overview'
})
const routerNav = useRouter()
const isAdminSubdomain = typeof window !== 'undefined' && window.location.hostname === 'admin.ixiera.online'
const crmDropdownOpen = ref(route.path === '/admin/crm')
function handlePipelineNavClick(isMobile: boolean) {
  if (route.path !== '/admin/crm') {
    crmDropdownOpen.value = true
    routerNav.push('/admin/crm')
  } else {
    crmDropdownOpen.value = !crmDropdownOpen.value
  }
}
</script>

<template>
  <div ref="containerRef" class="relative w-full">
    <button
      type="button"
      :disabled="store.isSyncing"
      @click="open = !open"
      class="w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl border theme-border bg-[var(--surface-2)] hover:border-[var(--border-strong)] disabled:opacity-75 transition text-left"
    >
      <div class="flex items-center gap-2.5 min-w-0">
        <div
          v-if="active?.profile_picture_url"
          class="w-7 h-7 rounded-full overflow-hidden shrink-0 border border-[var(--border)]"
        >
          <img :src="active.profile_picture_url" referrerpolicy="no-referrer" class="w-full h-full object-cover" />
        </div>
        <div
          v-else
          class="w-7 h-7 flex items-center justify-center rounded-full text-xs font-black theme-accent shrink-0"
        >
          {{ active?.username ? active.username.charAt(0).toUpperCase() : 'IX' }}
        </div>

        <div class="min-w-0">
          <div class="text-xs font-bold truncate theme-text">
            {{ active?.username ? '@' + active.username : ($i18n.locale === 'id' ? 'Hubungkan Akun' : 'Connect Account') }}
          </div>
          <div class="text-[10px] theme-text-muted truncate">
            {{
              store.isSyncing
                ? ($i18n.locale === 'id' ? 'Menyinkronkan data...' : 'Syncing data...')
                : ($i18n.locale === 'id'
                    ? `${totalConnected} akun terhubung`
                    : `${totalConnected} connected`)
            }}
          </div>
        </div>
      </div>

      <RefreshCw v-if="store.isSyncing" class="w-3.5 h-3.5 theme-text-muted shrink-0 animate-spin" />
      <ChevronDown
        v-else
        class="w-4 h-4 theme-text-muted shrink-0 transition-transform duration-150"
        :class="open ? 'rotate-180' : ''"
      />
    </button>

    <!-- Banner indikator jeda sinkronisasi -->
    <div
      v-if="store.isSyncing"
      class="fixed top-3 left-1/2 -translate-x-1/2 z-[60] flex items-center gap-2 px-4 py-2 rounded-full border border-zinc-700 bg-zinc-900/95 text-white text-xs font-medium shadow-2xl backdrop-blur"
    >
      <RefreshCw class="w-3.5 h-3.5 animate-spin text-emerald-400 shrink-0" />
      <span>{{ store.syncStatusText || ($i18n.locale === 'id' ? 'Menyinkronkan data akun...' : 'Syncing account data...') }}</span>
    </div>

    <div
      v-if="open"
      class="absolute left-0 right-0 min-w-[270px] mt-1.5 z-50 rounded-xl border theme-border theme-bg shadow-xl p-1.5 space-y-1.5 max-h-[82vh] overflow-y-auto"
    >
      <!-- Quick Controls: Theme & Language (Hemat Tempat) -->
      <div class="flex items-center justify-between gap-1.5 px-2 py-1.5 rounded-lg bg-[var(--surface-2)] border theme-border">
        <button
          type="button"
          @click="toggleTheme"
          class="flex items-center gap-1.5 px-2 py-1 rounded-md text-[11px] font-bold hover:theme-bg-hover transition theme-text"
        >
          <Sun v-if="theme === 'dark'" class="w-3.5 h-3.5" />
          <Moon v-else class="w-3.5 h-3.5" />
          <span>{{ theme === 'dark' ? 'Light' : 'Dark' }}</span>
        </button>

        <div class="flex items-center gap-1 text-[11px] font-bold">
          <button
            type="button"
            @click="setLang('id')"
            class="px-2 py-0.5 rounded transition"
            :class="locale === 'id' ? 'bg-zinc-900 text-white dark:bg-white dark:text-black' : 'theme-text-muted hover:theme-text'"
          >
            ID
          </button>
          <button
            type="button"
            @click="setLang('en')"
            class="px-2 py-0.5 rounded transition"
            :class="locale === 'en' ? 'bg-zinc-900 text-white dark:bg-white dark:text-black' : 'theme-text-muted hover:theme-text'"
          >
            EN
          </button>
        </div>
      </div>

      <!-- Section 1: Threads Accounts -->
      <div class="px-2 pt-0.5 flex items-center justify-between text-[10px] font-bold uppercase tracking-wider theme-text-muted">
        <span>Threads</span>
        <span>{{ store.accounts.length }}/{{ store.maxAccounts }}</span>
      </div>

      <div v-if="store.accounts.length === 0" class="px-2.5 py-1.5 text-xs theme-text-muted">
        {{ $i18n.locale === 'id' ? 'Belum ada akun Threads.' : 'No Threads accounts.' }}
      </div>

      <button
        v-for="acc in store.accounts"
        :key="acc.id"
        type="button"
        @click="selectAccount(acc.id)"
        class="w-full flex items-center justify-between gap-2 px-2.5 py-1.5 rounded-lg text-left transition"
        :class="acc.id === active?.id ? 'theme-bg-hover font-bold' : 'hover:theme-bg-hover'"
      >
        <div class="flex items-center gap-2 min-w-0">
          <div
            v-if="acc.profile_picture_url"
            class="w-6 h-6 rounded-full overflow-hidden shrink-0 border border-[var(--border)]"
          >
            <img :src="acc.profile_picture_url" referrerpolicy="no-referrer" class="w-full h-full object-cover" />
          </div>
          <div
            v-else
            class="w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-black theme-accent shrink-0"
          >
            {{ acc.username ? acc.username.charAt(0).toUpperCase() : 'TH' }}
          </div>
          <div class="min-w-0">
            <div class="text-xs truncate theme-text">@{{ acc.username || 'unknown' }}</div>
            <div class="text-[10px] theme-text-muted truncate">Threads · {{ acc.connection_status }}</div>
          </div>
        </div>

        <Check v-if="acc.id === active?.id" class="w-3.5 h-3.5 text-green-500 shrink-0" />
      </button>

      <!-- Section 2: Instagram Accounts -->
      <div class="pt-1 border-t theme-border">
        <div class="px-2 py-0.5 flex items-center justify-between text-[10px] font-bold uppercase tracking-wider theme-text-muted">
          <span>Instagram</span>
          <span>{{ socialStore.instagramAccounts.length }}</span>
        </div>

        <div v-if="socialStore.instagramAccounts.length === 0" class="px-2.5 py-1.5 text-[11px] theme-text-muted">
          {{ $i18n.locale === 'id' ? 'Belum ada akun Instagram.' : 'No Instagram connected.' }}
        </div>

        <RouterLink
          v-for="ig in socialStore.instagramAccounts"
          :key="ig.id"
          to="/profile/account"
          @click="open = false"
          class="w-full flex items-center justify-between gap-2 px-2.5 py-1.5 rounded-lg text-left hover:theme-bg-hover transition"
        >
          <div class="flex items-center gap-2 min-w-0">
            <div
              v-if="ig.profile_picture_url"
              class="w-6 h-6 rounded-full overflow-hidden shrink-0 border border-[var(--border)]"
            >
              <img :src="ig.profile_picture_url" referrerpolicy="no-referrer" class="w-full h-full object-cover" />
            </div>
            <div
              v-else
              class="w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-black theme-accent shrink-0"
            >
              {{ ig.username ? ig.username.charAt(0).toUpperCase() : 'IG' }}
            </div>
            <div class="min-w-0">
              <div class="text-xs font-semibold truncate theme-text">@{{ ig.username || 'instagram' }}</div>
              <div class="text-[10px] theme-text-muted truncate">Instagram · {{ ig.connection_status }}</div>
            </div>
          </div>
          <span class="px-1.5 py-0.5 rounded border theme-border text-[9px] font-bold uppercase theme-text-muted shrink-0">IG</span>
        </RouterLink>
      </div>

      <!-- Footer Action -->
      <div class="pt-1 border-t theme-border">
        <RouterLink
          to="/profile/account"
          @click="open = false"
          class="w-full flex items-center justify-center gap-1.5 px-2.5 py-2 rounded-lg text-xs font-bold theme-text hover:theme-bg-hover transition"
        >
          <Plus class="w-3.5 h-3.5" />
          <span>{{ $i18n.locale === 'id' ? 'Tambah / Kelola Semua Akun' : 'Add / Manage All Accounts' }}</span>
        </RouterLink>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ChevronDown, Check, Plus, RefreshCw, Sun, Moon } from 'lucide-vue-next'
import { useAccountStore } from '../stores/accounts'
import { useSocialAccountStore } from '../stores/socialAccounts'
import { useTheme } from '../composables/useTheme'

const store = useAccountStore()
const socialStore = useSocialAccountStore()
const { locale } = useI18n()
const { theme, toggle: toggleTheme } = useTheme()

const open = ref(false)
const containerRef = ref<HTMLElement | null>(null)

const active = computed(() => store.activeAccount)
const totalConnected = computed(() => store.accounts.length + socialStore.instagramAccounts.length)

function setLang(lang: 'id' | 'en') {
  locale.value = lang
  localStorage.setItem('ixiera_locale', lang)
}

async function selectAccount(id: string) {
  open.value = false
  await store.setActiveAccount(id, false)
}

function handleClickOutside(e: MouseEvent) {
  if (containerRef.value && !containerRef.value.contains(e.target as Node)) {
    open.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  if (!socialStore.initialized) {
    socialStore.fetchSocialAccounts()
  }
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

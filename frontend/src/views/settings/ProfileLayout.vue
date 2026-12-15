<template>
  <div>
    <!-- ROOT: Vertical menu -->
    <div v-if="isRoot">
      <div class="mb-6">
        <h1 class="text-2xl font-bold tracking-tight">{{ $t('menu.profile') }}</h1>
        <p class="text-sm theme-text-muted mt-1">
          {{ $i18n.locale === 'id' ? 'Kelola akun sosial media, notifikasi, otomasi, dan langganan workspace.' : 'Manage social accounts, notifications, automation, and workspace subscription.' }}
        </p>
      </div>

      <div class="space-y-2">
        <RouterLink
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="card p-4 flex items-center justify-between hover:border-[var(--border-strong)] transition group"
        >
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-lg flex items-center justify-center theme-bg-sec border theme-border">
              <component :is="item.icon" class="w-4 h-4 theme-text-muted" />
            </div>
            <div>
              <p class="text-sm font-bold">{{ item.label }}</p>
              <p class="text-[11px] theme-text-muted">{{ item.desc }}</p>
            </div>
          </div>
          <ChevronRight class="w-4 h-4 theme-text-muted opacity-50 group-hover:opacity-100 transition" />
        </RouterLink>
      </div>

      <button
        @click="handleLogout"
        type="button"
        class="w-full mt-6 py-3 px-4 rounded-lg border border-red-500/40 text-red-500 hover:bg-red-500/10 transition font-bold text-sm flex items-center justify-center gap-2"
      >
        <LogOut class="w-4 h-4" />
        Logout
      </button>
    </div>

    <!-- SUB-ROUTE: Back button + content -->
    <div v-else>
      <button
        @click="goBack"
        type="button"
        class="mb-4 -ml-2 flex items-center gap-1 px-2 py-1.5 rounded-md hover:theme-bg-hover transition theme-text-muted hover:theme-text text-sm font-medium"
      >
        <ChevronLeft class="w-4 h-4" />
        {{ $t('menu.profile') }}
      </button>
      <RouterView />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter, RouterView, RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Compass, Users, BellRing, Sparkles, History, MessageSquare, LayoutTemplate, BookOpen, CreditCard, LogOut, ChevronRight, ChevronLeft } from 'lucide-vue-next'
import { supabase } from '../../lib/supabase'

const route = useRoute()
const router = useRouter()
const { t, locale } = useI18n()

const isRoot = computed(() => route.path === '/profile' || route.path === '/profile/')

const menuItems = computed(() => {
  const isId = locale.value === 'id'
  return [
    {
      path: '/tutorial',
      icon: Compass,
      label: t('menu.tutorial'),
      desc: t('profile.desc_tutorial'),
    },
    {
      path: '/profile/account',
      icon: Users,
      label: isId ? 'Akun Sosial & Profil' : 'Social Accounts & Profile',
      desc: isId ? 'Hubungkan akun Threads, Instagram, dan kelola keamanan akun' : 'Connect Threads, Instagram accounts, and manage account security',
    },
    {
      path: '/profile/integrations',
      icon: BellRing,
      label: isId ? 'Notifikasi & Webhook' : 'Notifications & Webhooks',
      desc: isId ? 'Bot Telegram, aturan alert harian, dan webhook eksternal' : 'Telegram bot, daily alert rules, and external webhooks',
    },
    {
      path: '/profile/automation',
      icon: Sparkles,
      label: t('settings.tabs.automation'),
      desc: t('profile.desc_automation'),
    },
    {
      path: '/profile/activity-logs',
      icon: History,
      label: t('settings.tabs.logs'),
      desc: t('profile.desc_logs'),
    },
    {
      path: '/profile/auto-reply',
      icon: MessageSquare,
      label: t('settings.tabs.auto_reply'),
      desc: t('profile.desc_auto_reply'),
    },
    {
      path: '/profile/templates',
      icon: LayoutTemplate,
      label: t('settings.tabs.templates'),
      desc: t('profile.desc_templates'),
    },
    {
      path: '/profile/knowledge',
      icon: BookOpen,
      label: t('settings.tabs.knowledge'),
      desc: t('profile.desc_knowledge'),
    },
    {
      path: '/profile/ai',
      icon: CreditCard,
      label: t('settings.tabs.ai'),
      desc: t('profile.desc_ai'),
    },
  ]
})

function goBack() {
  router.push('/profile')
}

async function handleLogout() {
  await supabase.auth.signOut()
  window.location.href = '/login'
}
</script>

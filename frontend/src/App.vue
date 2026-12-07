<template>
  <div v-if="loading" class="h-screen w-screen flex items-center justify-center theme-bg">
    <p class="text-xs font-medium tracking-widest animate-pulse theme-text-muted">LOADING...</p>
  </div>

  <div v-else-if="!session" class="min-h-screen w-full overflow-x-hidden theme-bg">
    <RouterView />
  </div>

  <div v-else-if="isAdminPage" class="min-h-screen w-full overflow-x-hidden theme-bg theme-text">
    <RouterView />
  </div>

  <!-- LAYOUT UTAMA -->
  <div v-else class="flex min-h-screen w-full theme-bg theme-text">
    <AppSidebar
      :open="sidebarOpen"
      :email="session.user.email"
      :isAdmin="isUserAdmin"
      @close="sidebarOpen = false"
      @logout="handleLogout"
      class="hidden md:flex"
    />

    <div class="flex-1 flex flex-col min-w-0 w-full">
      <!-- TOP BAR MOBILE UNTUK SWITCH AKUN -->
      <header class="md:hidden sticky top-0 z-30 flex items-center justify-between gap-2 px-4 py-2.5 border-b theme-border theme-bg/95 backdrop-blur-sm">
        <div class="flex-1 min-w-0 max-w-[230px]">
          <AccountSwitcher />
        </div>
        <RouterLink
          v-if="isUserAdmin"
          to="/admin"
          class="px-2.5 py-1.5 rounded-lg text-xs font-bold text-white bg-black dark:bg-white dark:text-black shrink-0"
        >
          Admin
        </RouterLink>
      </header>

      <main class="flex-1 p-4 md:p-8 w-full pb-20 md:pb-8">
        <div class="max-w-5xl mx-auto h-full flex flex-col w-full">
          <RouterView :key="accountStore.activeAccountId || 'no-account'" />
        </div>
      </main>
    </div>
    <AiAgentBubble />
    <AssistantBubbleTrigger
      v-if="accountStore.activeAccount"
      :has-pending-action="hasPendingAssistantAction"
      @open="openAssistantWorkspace"
    />
    <AssistantFullScreenModal
      v-if="accountStore.activeAccount"
      :open="assistantOpen"
      :account="accountStore.activeAccount"
      :context="assistantContext"
      :active-session-id="activeSessionId"
      :messages="assistantMessages"
      :sending="assistantSending"
      :mode="assistantMode"
      :executing-msg-id="executingActionMsgId"
      :feedback="assistantFeedback"
      @close="assistantOpen = false"
      @new-session="createAssistantSession"
      @select-session="loadSessionMessages"
      @send="sendAssistantMessage"
      @update:mode="(m) => (assistantMode = m)"
      @execute-action="handleExecuteAction"
      @cancel-action="handleCancelAction"
      @clear-feedback="assistantFeedback = ''"
    />
    <BottomNav />
  </div>
  <NotifyOverlay />
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import AssistantBubbleTrigger from './components/ai-assistant/AssistantBubbleTrigger.vue'
import AssistantFullScreenModal from './components/ai-assistant/AssistantFullScreenModal.vue'

const ASSISTANT_API = `${import.meta.env.VITE_API_URL || 'https://api.ixiera.online'}/api/v1/assistant`
const assistantOpen = ref(false)
const assistantSending = ref(false)
const executingActionMsgId = ref<string | null>(null)
const assistantMode = ref<'hemat' | 'seimbang' | 'maksimal'>('seimbang')
const assistantContext = ref<any>(null)
const activeSessionId = ref<string | null>(null)
const assistantMessages = ref<any[]>([])
const assistantFeedback = ref('')

const hasPendingAssistantAction = computed(() =>
  assistantMessages.value.some((m) => m.role === 'assistant' && m.action_status === 'pending')
)

async function refreshAssistantContext() {
  const accId = accountStore.activeAccountId
  if (!accId) return
  try {
    const res = await fetch(`${ASSISTANT_API}/context/${accId}`)
    if (!res.ok) return
    const data = await res.json()
    assistantContext.value = data
    if (!activeSessionId.value && data.active_session_id) {
      activeSessionId.value = data.active_session_id
    }
    if (data.messages && (!assistantMessages.value.length || activeSessionId.value === data.active_session_id)) {
      assistantMessages.value = data.messages
    }
  } catch {
    // silent
  }
}

async function openAssistantWorkspace() {
  assistantOpen.value = true
  assistantFeedback.value = ''
  await refreshAssistantContext()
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
    activeSessionId.value = data.session?.id || null
    assistantMessages.value = []
    await refreshAssistantContext()
  }
}

async function loadSessionMessages(sessionId: string) {
  const accId = accountStore.activeAccountId
  if (!accId) return
  activeSessionId.value = sessionId
  const res = await fetch(`${ASSISTANT_API}/sessions/${sessionId}/messages?account_id=${accId}`)
  if (res.ok) {
    const data = await res.json()
    assistantMessages.value = data.messages || []
  }
}

async function sendAssistantMessage(text: string) {
  const accId = accountStore.activeAccountId
  if (!accId || !text.trim()) return
  assistantSending.value = true
  assistantFeedback.value = ''

  const tempId = `tmp-${Date.now()}`
  assistantMessages.value.push({
    id: tempId,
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
        session_id: activeSessionId.value,
        message: text,
        mode: assistantMode.value,
      }),
    })
    const data = await res.json()
    if (!res.ok) {
      assistantFeedback.value = data.detail || 'Gagal mengirim pesan ke asisten.'
      return
    }
    activeSessionId.value = data.session_id
    if (data.message) {
      assistantMessages.value.push(data.message)
    }
    if (typeof data.remaining_tokens === 'number' && accountStore.activeAccount) {
      accountStore.activeAccount.credit_balance = data.remaining_tokens
    }
    await refreshAssistantContext()
  } catch (e: any) {
    assistantFeedback.value = e.message || 'Kesalahan jaringan.'
  } finally {
    assistantSending.value = false
  }
}

async function handleExecuteAction(ev: { messageId: string; action: any }) {
  const accId = accountStore.activeAccountId
  if (!accId) return
  executingActionMsgId.value = ev.messageId
  assistantFeedback.value = ''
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
      assistantFeedback.value = data.detail || 'Gagal menjalankan aksi.'
      return
    }
    const target = assistantMessages.value.find((m) => m.id === ev.messageId)
    if (target) target.action_status = 'executed'
    assistantFeedback.value = data.message || 'Aksi berhasil dijalankan.'
    if (typeof data.remaining_tokens === 'number' && accountStore.activeAccount) {
      accountStore.activeAccount.credit_balance = data.remaining_tokens
    }
    await refreshAssistantContext()
  } catch (e: any) {
    assistantFeedback.value = e.message || 'Gagal mengeksekusi aksi.'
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

import { ref, onMounted, computed } from 'vue'
import { RouterView, RouterLink, useRouter, useRoute } from 'vue-router'
import { supabase } from './lib/supabase'
import AppSidebar from './components/AppSidebar.vue'
import AccountSwitcher from './components/AccountSwitcher.vue'
import NotifyOverlay from './components/NotifyOverlay.vue'
import BottomNav from './components/BottomNav.vue'
import AiAgentBubble from './components/AiAgentBubble.vue'
import { useTheme } from './composables/useTheme'
import { useAccountStore } from './stores/accounts'

const router = useRouter()
const route = useRoute()
const accountStore = useAccountStore()

const session = ref<any>(null)
const loading = ref(true)
const sidebarOpen = ref(false)

const isAdminPage = computed(() => route.path.startsWith('/admin'))
const isUserAdmin = computed(() => {
  return session.value?.user?.email === 'jepri097@gmail.com' || accountStore.effectiveRole === 'admin'
})

const { initTheme } = useTheme()
initTheme()

async function handleLogout() {
  await supabase.auth.signOut()
  accountStore.reset()
  session.value = null
  router.push('/login')
}

onMounted(async () => {
  const { data } = await supabase.auth.getSession()
  session.value = data.session
  if (data.session) {
    await accountStore.fetchAccounts(true)
  }
  loading.value = false

  supabase.auth.onAuthStateChange(async (_event, _session) => {
    session.value = _session
    if (_session) {
      await accountStore.fetchAccounts(true)
    } else {
      accountStore.reset()
    }
  })
})
</script>

<template>
  <div class="space-y-6 relative pb-24 w-full overflow-x-hidden">
    <div class="flex flex-wrap justify-between items-center gap-4">
      <div>
        <h1 class="text-2xl font-bold tracking-tight flex items-center gap-2">
          <MessageSquare class="w-6 h-6 theme-text-muted hidden sm:block" />
          {{ $t('comments.title') }}
        </h1>
        <p class="text-sm theme-text-muted mt-1">{{ $t('comments.subtitle') }}</p>
      </div>
      <div class="flex items-center gap-3">
        <button @click="syncRepliesManual" :disabled="isSyncing || isBulkProcessing || syncCooldown > 0" class="btn btn-primary btn-sm whitespace-nowrap shadow-sm hover:shadow-md transition-shadow">
          <span v-if="isSyncing" class="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
          <RefreshCw v-else-if="syncCooldown > 0" class="w-3.5 h-3.5 opacity-50" />
          <RefreshCw v-else class="w-3.5 h-3.5" />
          <span v-if="syncCooldown > 0">Tunggu {{ syncCooldown }}s</span>
          <span v-else>{{ isSyncing ? $t('common.syncing') : $t('comments.sync') }}</span>
        </button>
      </div>
    </div>

    <!-- AI SETTINGS BAR -->
    <div class="p-4 rounded-xl border theme-border flex flex-col md:flex-row md:items-center justify-between gap-4 theme-bg-sec shadow-sm">
      <div class="flex items-center gap-3">
        <div class="flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-bold transition-colors w-full md:w-auto justify-center theme-text"
          :style="isUsingOwnKey ? 'border-color: var(--border-strong);' : (aiCredits > 0 ? 'border-color: var(--border-strong);' : 'border-color: var(--danger); color: var(--danger);')">
          <span class="w-2 h-2 rounded-full shrink-0" :style="isUsingOwnKey ? 'background: var(--text-primary);' : (aiCredits > 0 ? 'background: var(--text-primary);' : 'background: var(--danger);')"></span>
          <span v-if="isUsingOwnKey">Unlimited (Own Key)</span>
          <span v-else-if="aiCredits > 0">{{ aiCredits.toLocaleString('id-ID') }} Tokens Left</span>
          <span v-else>Out of Tokens</span>
        </div>
      </div>
      <div class="grid grid-cols-2 md:flex items-center gap-2 w-full md:w-auto">
        <Select v-model="aiProvider" :options="[{label: 'Groq', value: 'groq'}, {label: 'Gemini', value: 'gemini'}]" @update:model-value="fetchModels" class="w-full" />
        <Select v-model="aiModel" :options="availableModels" :disabled="isLoadingModels" class="w-full md:min-w-[150px]" />
      </div>
    </div>

    <!-- SEARCH & FILTER -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
      <div class="md:col-span-2 relative">
        <Search class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 theme-text-muted" />
        <input v-model="searchQuery" type="text" :placeholder="$t('comments.search_ph')" class="input w-full pl-9" />
      </div>
      <div class="w-full">
        <Select
          v-model="filterCategory"
          :options="[
            { label: $t('comments.filter_all'), value: 'all' },
            { label: $t('comments.filter_priority'), value: 'priority' },
            { label: $t('comments.filter_question'), value: 'question' },
            { label: $t('comments.filter_praise'), value: 'praise' },
            { label: $t('comments.filter_neutral'), value: 'neutral' },
            { label: $t('comments.filter_spam'), value: 'spam' },
            { label: $t('comments.filter_toxic'), value: 'toxic' }
          ]"
        />
      </div>
    </div>

    <!-- TABS -->
    <div class="w-full border-b theme-border pb-0 overflow-x-auto hide-scrollbar">
      <div class="flex items-center gap-5 w-max pb-3">
        <button @click="activeTab = 'review'; displayLimit = 5" class="text-xs font-bold transition whitespace-nowrap pb-1 border-b-2 -mb-[13px] flex items-center gap-1.5 hover:theme-text" :class="tabClass('review')">
          <Inbox class="w-3.5 h-3.5" /> {{ $t('comments.tab_review') }} ({{ reviewCount }})
        </button>
        <button @click="activeTab = 'priority'; displayLimit = 5" class="text-xs font-bold transition whitespace-nowrap pb-1 border-b-2 -mb-[13px] flex items-center gap-1.5 hover:theme-text" :class="tabClass('priority')">
          <AlertTriangle class="w-3.5 h-3.5" /> {{ $t('comments.tab_priority') }} ({{ priorityCount }})
        </button>
        <button @click="activeTab = 'conversation'; displayLimit = 5" class="text-xs font-bold transition whitespace-nowrap pb-1 border-b-2 -mb-[13px] flex items-center gap-1.5 hover:theme-text" :class="tabClass('conversation')">
          <MessagesSquare class="w-3.5 h-3.5" /> {{ $t('comments.tab_conversation') }} ({{ conversationCount }})
        </button>
        <button @click="activeTab = 'history'; displayLimit = 5" class="text-xs font-bold transition whitespace-nowrap pb-1 border-b-2 -mb-[13px] flex items-center gap-1.5 hover:theme-text" :class="tabClass('history')">
          <History class="w-3.5 h-3.5" /> {{ $t('comments.tab_history') }} ({{ historyCount }})
        </button>
        <button @click="switchToMentions" class="text-xs font-bold transition whitespace-nowrap pb-1 border-b-2 -mb-[13px] flex items-center gap-1.5 hover:theme-text" :class="tabClass('mentions')">
          <AtSign class="w-3.5 h-3.5" /> Mentions ({{ mentionsList.length }})
        </button>
      </div>
    </div>

    <!-- SELECT ALL -->
    <div v-if="activeTab !== 'history' && activeTab !== 'mentions' && currentReplies.length > 0" class="flex justify-end pt-2">
      <label class="flex items-center gap-2 cursor-pointer text-xs font-bold theme-text-muted hover:theme-text">
        <input type="checkbox" :checked="isAllSelected" @change="toggleSelectAll" class="w-4 h-4 rounded border-gray-300 text-black focus:ring-black dark:text-white dark:focus:ring-white" />
        {{ $t('comments.select_all') }}
      </label>
    </div>

    <div v-if="activeTab === 'mentions'" class="space-y-4">
      <div class="flex items-center justify-between gap-3 p-3.5 rounded-xl border theme-border theme-bg-sec">
        <p class="text-xs theme-text-muted">Postingan publik yang menyebut (@mention) akun Threads Anda.</p>
        <button @click="fetchMentions(true)" :disabled="loadingMentions" class="btn btn-secondary btn-sm shrink-0">
          <RefreshCw class="w-3.5 h-3.5" :class="{ 'animate-spin': loadingMentions }" />
          <span>{{ loadingMentions ? 'Memuat...' : 'Refresh Mentions' }}</span>
        </button>
      </div>

      <div v-if="loadingMentions" class="p-12 text-center text-xs theme-text-muted animate-pulse">Memuat daftar mentions...</div>

      <div v-else-if="mentionsList.length === 0" class="card p-8 text-center flex flex-col items-center gap-2 text-xs theme-text-muted">
        <AtSign class="w-8 h-8 opacity-20" />
        Belum ada mention publik ditemukan untuk akun ini.
      </div>

      <div v-else class="space-y-4">
        <div v-for="m in mentionsList" :key="m.id" class="card p-4 md:p-6 space-y-3">
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-xs font-bold theme-text">@{{ m.username }}</span>
              <Badge v-if="m.replied" variant="accent">Sudah Dibalas</Badge>
            </div>
            <div class="flex items-center gap-3">
              <span v-if="m.timestamp" class="text-[11px] theme-text-muted">{{ formatDate(m.timestamp) }}</span>
              <a v-if="m.permalink" :href="m.permalink" target="_blank" rel="noopener noreferrer" class="text-xs font-bold theme-text-muted hover:theme-text">
                Buka Post
              </a>
            </div>
          </div>

          <div class="p-3.5 rounded-xl theme-bg-sec border theme-border space-y-2">
            <p class="text-xs font-medium whitespace-pre-wrap break-words">{{ m.text || '(Media mention)' }}</p>
          </div>

          <div class="p-3.5 rounded-xl theme-bg-sec border theme-border space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase theme-text-sec">Balas Mention</span>
              <button
                type="button"
                @click="generateMentionDraft(m)"
                :disabled="generatingMentionId === m.id || !m.text"
                class="btn btn-secondary btn-sm"
              >
                <Sparkles class="w-3 h-3" />
                <span>{{ generatingMentionId === m.id ? 'Generating...' : 'AI Reply' }}</span>
              </button>
            </div>
            <textarea v-model="m.draftText" rows="2" placeholder="Tulis balasan untuk mention ini..." class="textarea w-full text-xs"></textarea>
            <div class="flex justify-end">
              <button
                type="button"
                @click="sendMentionReply(m)"
                :disabled="sendingMentionId === m.id || !m.draftText || !m.draftText.trim()"
                class="btn btn-primary btn-sm"
              >
                <Send class="w-3 h-3" />
                <span>{{ sendingMentionId === m.id ? 'Mengirim...' : 'Kirim Balasan' }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="loading" class="p-12 text-center text-xs theme-text-muted animate-pulse">{{ $t('common.loading') }}</div>

    <div v-else-if="activeTab !== 'history'" class="space-y-4">
      <div v-if="currentReplies.length === 0" class="card p-8 text-center flex flex-col items-center gap-2 text-xs theme-text-muted">
        <MessageSquare class="w-8 h-8 opacity-20" />
        {{ emptyMessage }}
      </div>

      <div v-for="item in currentReplies" :key="item.id" class="card p-4 md:p-6 space-y-3 md:space-y-4 transition-all" :class="{'border-[var(--text-primary)] shadow-md': selectedIds.has(item.id)}">
        <div class="flex items-start gap-3">
          <input type="checkbox" :checked="selectedIds.has(item.id)" @change="toggleSelection(item.id)" class="w-4 h-4 mt-1 rounded border-gray-300 text-black focus:ring-black dark:text-white dark:focus:ring-white shrink-0" />
          <div class="flex-1 space-y-1 min-w-0">
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-[10px] font-bold uppercase tracking-wide theme-text">@{{ item.author_username }}</span>
              <Badge>{{ item.classification || 'unclassified' }}</Badge>
              <span v-if="item.is_lead" class="badge badge-accent text-[9px] flex items-center gap-1">
                <span class="w-1.5 h-1.5 rounded-full animate-pulse" style="background: currentColor;"></span>
                Lead
              </span>
            </div>
            <p class="text-[10px] md:text-xs theme-text-muted flex items-center gap-1">
              <Clock class="w-3 h-3" /> {{ formatDate(item.replied_at) }}
            </p>
          </div>
        </div>

        <div class="p-3 md:p-3.5 rounded-xl theme-bg-sec border theme-border space-y-3 ml-0 md:ml-7">
          <div v-if="item.media_url" class="rounded-lg overflow-hidden border theme-border max-w-full md:max-w-sm">
            <img :src="item.media_url" alt="Comment media" class="w-full h-auto object-cover" />
          </div>
          <p v-if="item.text" class="text-xs font-semibold whitespace-pre-wrap break-words">{{ item.text }}</p>
          <p v-else-if="!item.media_url" class="text-xs italic theme-text-muted">(No text content)</p>
        </div>

        <div v-if="item.auto_reply_eligible" class="p-3 md:p-4 rounded-xl theme-bg-sec border theme-border ml-0 md:ml-7 shadow-inner">
          <div class="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2 mb-2">
            <div class="flex items-center gap-2">
              <span class="text-[10px] font-bold uppercase theme-text-sec">{{ $t('comments.draft_reply') }}</span>
              <Badge v-if="item.draft_mode === 'template'" variant="default">{{ $t('comments.from_template') }}</Badge>
              <Badge v-else-if="item.draft_mode === 'llm'" variant="accent">{{ $t('comments.ai_generated') }}</Badge>
            </div>
            <button @click="generateAIDraft(item)" :disabled="generatingId === item.id || !item.text || isBulkProcessing" class="btn btn-secondary btn-sm w-full sm:w-auto" :class="{'opacity-50 cursor-not-allowed': !item.text || isBulkProcessing}">
              <span v-if="generatingId === item.id" class="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
              <Sparkles v-else class="w-3 h-3" />
              <span>{{ generatingId === item.id ? $t('comments.generating') : $t('comments.regenerate_ai') }}</span>
            </button>
          </div>
          <textarea v-model="item.draftText" rows="3" :placeholder="$t('comments.draft_ph')" class="textarea w-full text-xs"></textarea>
        </div>

        <div class="flex justify-end items-center gap-2 md:gap-3 ml-0 md:ml-7">
          <button v-if="item.log_id" @click="cancelOrDeleteLog(item)" :disabled="isBulkProcessing" class="btn btn-ghost btn-sm flex items-center gap-1">
            <X class="w-3.5 h-3.5" /> Cancel
          </button>
          <button @click="skipReply(item)" :disabled="isBulkProcessing" class="btn btn-ghost btn-sm">{{ $t('comments.ignore') }}</button>
          <button @click="approveAndPublish(item)" :disabled="approvingId === item.id || !item.draftText || isBulkProcessing" class="btn btn-primary btn-sm">
            <span v-if="approvingId === item.id" class="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
            <Send v-else class="w-3 h-3" />
            <span>{{ approvingId === item.id ? $t('comments.publishing') : $t('comments.publish') }}</span>
          </button>
        </div>
      </div>

      <div v-if="remainingCount > 0" class="pt-2 flex justify-center">
        <button @click="displayLimit += 5" class="btn btn-secondary btn-sm w-full sm:w-auto">
          Load More (+{{ Math.min(remainingCount, 5) }} dari {{ remainingCount }} tersisa)
        </button>
      </div>
    </div>

    <div v-else class="card overflow-hidden">
      <div v-if="historyReplies.length === 0" class="p-12 text-center flex flex-col items-center gap-2 text-xs theme-text-muted">
        <History class="w-8 h-8 opacity-20" />
        {{ $t('comments.no_history') }}
      </div>
      <div v-else class="list-divided">
        <div v-for="item in historyReplies" :key="item.id" class="p-4 md:p-5 space-y-2">
          <div class="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2">
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-[10px] font-bold uppercase tracking-wide theme-text">@{{ item.author_username }}</span>
              <Badge :variant="historyBadgeVariant(item)">{{ historyBadgeLabel(item) }}</Badge>
            </div>
            <div class="flex items-center gap-3">
              <span class="text-[10px] md:text-xs theme-text-muted shrink-0 flex items-center gap-1">
                <Clock class="w-3 h-3" /> {{ formatDate(item.replied_at) }}
              </span>
              <button @click="cancelOrDeleteLog(item)" class="text-[11px] font-bold theme-text-muted hover:theme-text flex items-center gap-1 transition">
                <Trash2 class="w-3.5 h-3.5" /> Hapus
              </button>
            </div>
          </div>
          <p class="text-xs theme-text-muted italic whitespace-pre-wrap break-words">{{ item.text }}</p>
          <p v-if="item.draftText" class="text-xs font-medium p-3 rounded-lg theme-bg-sec border theme-border mt-2 whitespace-pre-wrap break-words">{{ item.draftText }}</p>
        </div>
      </div>
    </div>

    <Transition name="fade">
      <div v-if="selectedIds.size > 0" class="fixed bottom-6 left-4 right-4 md:left-1/2 md:-translate-x-1/2 md:right-auto z-50 flex flex-col md:flex-row items-center gap-3 md:gap-4 px-4 md:px-6 py-3 rounded-2xl md:rounded-full shadow-2xl border theme-border-strong theme-bg md:min-w-[300px] justify-between">
        <div class="flex items-center justify-between w-full md:w-auto gap-3">
          <span class="text-xs md:text-sm font-bold theme-text whitespace-nowrap">{{ $t('comments.bulk_selected', { n: selectedIds.size }) }}</span>
          <div class="hidden md:block w-px h-4 bg-current opacity-20"></div>
        </div>
        <div class="flex items-center justify-between w-full md:w-auto gap-3">
          <button @click="handleBulkGenerate" :disabled="isBulkProcessing" class="text-[11px] md:text-xs font-bold theme-text hover:opacity-70 transition flex items-center gap-1.5">
            <span v-if="isBulkProcessing" class="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
            <Sparkles v-else class="w-3.5 h-3.5" />
            {{ $t('comments.bulk_generate') }}
          </button>
          <button @click="handleBulkIgnore" :disabled="isBulkProcessing" class="text-[11px] md:text-xs font-bold theme-text-muted hover:theme-text transition flex items-center gap-1.5">
            <EyeOff class="w-3.5 h-3.5" />
            {{ $t('comments.bulk_ignore') }}
          </button>
          <button @click="handleBulkPublish" :disabled="isBulkProcessing" class="text-[11px] md:text-xs font-bold theme-text hover:opacity-70 transition flex items-center gap-1.5">
            <Send class="w-3.5 h-3.5" />
            {{ $t('comments.bulk_publish') }}
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { supabase } from '../lib/supabase'
import { useNotify } from '../composables/useNotify'
import { useI18n } from 'vue-i18n'
import { Badge, Select } from '../components/ui'
import { useAccountStore } from '../stores/accounts'
import { readSwrCache, writeSwrCache } from '../utils/swrCache'

const accountStore = useAccountStore()
import { MessageSquare, RefreshCw, Search, Inbox, AlertTriangle, MessagesSquare, History, Clock, Sparkles, Send, EyeOff, AtSign, Trash2, X } from 'lucide-vue-next'

const { showToast, askConfirm } = useNotify()
const { t } = useI18n()
const loading = ref(true)
const isSyncing = ref(false)
const approvingId = ref<string | null>(null)
const generatingId = ref<string | null>(null)
const activeTab = ref<'review' | 'priority' | 'conversation' | 'history' | 'mentions'>('review')
const displayLimit = ref(5)
const mentionsList = ref<any[]>([])
const loadingMentions = ref(false)
const generatingMentionId = ref<string | null>(null)
const sendingMentionId = ref<string | null>(null)
const repliesData = ref<any[]>([])

const searchQuery = ref('')
const filterCategory = ref('all')
const selectedIds = ref<Set<string>>(new Set())
const isBulkProcessing = ref(false)

const aiProvider = ref('groq')
const aiModel = ref('')
const availableModels = ref<{id: string, name: string}[]>([])
const isLoadingModels = ref(false)
const aiCredits = ref(20)
const customGeminiKey = ref('')
const customGroqKey = ref('')
const currentAccountId = ref<string | null>(null)

const syncCooldown = ref(0)
let cooldownInterval: ReturnType<typeof setInterval> | null = null

const isUsingOwnKey = computed(() => {
  if (aiProvider.value === 'groq') return !!customGroqKey.value
  return !!customGeminiKey.value
})

const AUTO_REPLY_CATEGORIES = ['praise', 'neutral', 'question']

function isProcessed(r: any) { return r.log_status === 'sent' || r.log_status === 'skipped' }

const sortByNewest = (a: any, b: any) => new Date(b.replied_at).getTime() - new Date(a.replied_at).getTime()

const reviewReplies = computed(() => repliesData.value.filter(r => !r.is_own && (r.log_status === 'pending_review' || r.log_status === 'approved')).sort(sortByNewest))
const priorityReplies = computed(() => repliesData.value.filter(r => !r.is_own && (r.is_lead || r.classification === 'question') && !isProcessed(r)).sort(sortByNewest))
const conversationReplies = computed(() => repliesData.value.filter(r => !r.is_own && !isProcessed(r)).sort(sortByNewest))
const historyReplies = computed(() => repliesData.value.filter(r => !r.is_own && (r.log_status === 'sent' || r.log_status === 'skipped')).sort(sortByNewest).slice(0, 5))

const reviewCount = computed(() => reviewReplies.value.length)
const priorityCount = computed(() => priorityReplies.value.length)
const conversationCount = computed(() => conversationReplies.value.length)
const historyCount = computed(() => historyReplies.value.length)

const filteredRepliesAll = computed(() => {
  let base: any[] = []
  if (activeTab.value === 'review') base = reviewReplies.value
  else if (activeTab.value === 'priority') base = priorityReplies.value
  else if (activeTab.value === 'conversation') base = conversationReplies.value

  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase()
    base = base.filter(r => (r.text && r.text.toLowerCase().includes(q)) || (r.author_username && r.author_username.toLowerCase().includes(q)))
  }

  if (filterCategory.value !== 'all') {
    if (filterCategory.value === 'priority') base = base.filter(r => r.is_lead || r.classification === 'question')
    else base = base.filter(r => r.classification === filterCategory.value)
  }

  return base
})

const currentReplies = computed(() => filteredRepliesAll.value.slice(0, displayLimit.value))
const remainingCount = computed(() => Math.max(0, filteredRepliesAll.value.length - currentReplies.value.length))

const emptyMessage = computed(() => {
  if (searchQuery.value || filterCategory.value !== 'all') return t('comments.no_data')
  if (activeTab.value === 'review') return t('comments.no_review')
  if (activeTab.value === 'priority') return t('comments.no_priority')
  if (activeTab.value === 'conversation') return t('comments.no_conversation')
  return t('comments.no_history')
})

const isAllSelected = computed(() => currentReplies.value.length > 0 && currentReplies.value.every(r => selectedIds.value.has(r.id)))

function toggleSelectAll() {
  if (isAllSelected.value) currentReplies.value.forEach(r => selectedIds.value.delete(r.id))
  else currentReplies.value.forEach(r => selectedIds.value.add(r.id))
}

function toggleSelection(id: string) {
  if (selectedIds.value.has(id)) selectedIds.value.delete(id)
  else selectedIds.value.add(id)
}

function tabClass(tab: string) {
  return activeTab.value === tab ? 'border-current theme-text' : 'border-transparent theme-text-muted hover:theme-text'
}

function formatDate(isoString: string) {
  if (!isoString) return ''
  return new Date(isoString).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

function historyBadgeVariant(item: any) { if (item.is_own) return 'default'; if (item.log_status === 'sent') return 'accent'; return 'default' }
function historyBadgeLabel(item: any) { if (item.is_own) return 'own reply'; if (item.log_status === 'sent') return 'sent'; if (item.log_status === 'skipped') return 'skipped'; return item.log_status || 'unknown' }

async function fetchModels() {
  if (!currentAccountId.value) return
  isLoadingModels.value = true
  try {
    const res = await fetch(`https://api.ixiera.online/api/v1/rag/models/${aiProvider.value}?account_id=${currentAccountId.value}`)
    const data = await res.json()
    if (data.models && data.models.length > 0) {
      availableModels.value = data.models.map((m: any) => ({ label: m.name, value: m.id }))
      aiModel.value = data.models[0].id
    } else { availableModels.value = []; aiModel.value = '' }
  } catch (err) { console.error(err) } finally { isLoadingModels.value = false }
}

async function safeSaveLog(payload: any) {
  const { id, ...dataToSave } = payload
  const { data: existing } = await supabase.schema('threads').from('auto_reply_logs').select('id').eq('reply_id', dataToSave.reply_id).maybeSingle()
  if (existing && existing.id) {
    const { data, error } = await supabase.schema('threads').from('auto_reply_logs').update(dataToSave).eq('id', existing.id).select().single()
    if (error) throw error
    return data
  } else {
    const { data, error } = await supabase.schema('threads').from('auto_reply_logs').insert(dataToSave).select().single()
    if (error) throw error
    return data
  }
}

async function fetchReplies() {
  const cachedId = accountStore.activeAccountId
  const cachedReplies = cachedId ? readSwrCache<any[]>(`inbox_${cachedId}`) : null
  if (cachedReplies && cachedReplies.length > 0) {
    repliesData.value = cachedReplies
    loading.value = false
  } else {
    loading.value = true
  }
  const account = await accountStore.ensureActiveAccount()
  if (!account) { loading.value = false; return }

  currentAccountId.value = account.id
  aiCredits.value = account.credit_balance ?? 20
  customGeminiKey.value = account.custom_gemini_key || ''
  customGroqKey.value = account.custom_groq_key || ''
  if (account.ai_provider) aiProvider.value = account.ai_provider
  // Jalankan fetchModels paralel di background agar tidak memblokir loading daftar komentar
  fetchModels()

  const { data: repliesRaw, error: repliesErr } = await supabase
    .schema('threads')
    .from('replies')
    .select('*')
    .eq('account_id', account.id)
    .order('replied_at', { ascending: false })
    .limit(60)

  if (repliesErr) {
    console.error('Failed to fetch replies:', repliesErr)
    loading.value = false
    return
  }

  if (repliesRaw && repliesRaw.length > 0) {
    const replyIds = repliesRaw.map(r => r.id)
    const { data: logsRaw } = await supabase
      .schema('threads')
      .from('auto_reply_logs')
      .select('*')
      .in('reply_id', replyIds)
    const logsArray = logsRaw || []

    repliesData.value = repliesRaw.map(r => {
      const log = logsArray.find(l => l.reply_id === r.id)
      let draft_mode = null;
      if (log && log.llm_meta) draft_mode = log.llm_meta.mode || (log.llm_meta.category ? 'template' : 'llm');
      return { ...r, log_id: log ? log.id : null, draftText: log ? log.final_text : '', log_status: log ? log.status : 'unprocessed', auto_reply_eligible: AUTO_REPLY_CATEGORIES.includes(r.classification), draft_mode }
    })
  } else { repliesData.value = [] }

  writeSwrCache(`inbox_${account.id}`, repliesData.value)
  selectedIds.value.clear()
  loading.value = false
}

async function syncRepliesManual() {
  if (syncCooldown.value > 0) return // Prevent click if on cooldown
  isSyncing.value = true
  try {
    const res = await fetch('https://api.ixiera.online/api/v1/leads/sync-replies', { method: 'GET' })
    if (!res.ok) throw new Error('Sync failed')
    showToast('Sync complete!', 'success')
    await fetchReplies()
    
    // Set cooldown for 60 seconds
    syncCooldown.value = 60
    if (cooldownInterval) clearInterval(cooldownInterval)
    cooldownInterval = setInterval(() => {
      syncCooldown.value--
      if (syncCooldown.value <= 0) {
        if (cooldownInterval) clearInterval(cooldownInterval)
      }
    }, 1000)

  } catch (err: any) { showToast('Sync failed: ' + err.message, 'error') } finally { isSyncing.value = false }
}

async function generateAIDraft(item: any) {
  generatingId.value = item.id
  try {
    const res = await fetch('https://api.ixiera.online/api/v1/rag/generate-reply', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ account_id: item.account_id, user_comment: item.text, author_username: item.author_username, provider: aiProvider.value, model_name: aiModel.value, reply_id: item.id })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Failed to generate')

    item.draftText = data.reply
    item.draft_mode = 'llm'
    await accountStore.fetchAccounts(true)
    if (accountStore.activeAccount) aiCredits.value = accountStore.activeAccount.credit_balance ?? aiCredits.value

    const savedData = await safeSaveLog({ account_id: item.account_id, reply_id: item.id, status: 'pending_review', final_text: data.reply, llm_meta: { incoming_comment: item.text, username: item.author_username, model: aiModel.value, mode: 'llm' } })
    if (savedData) { item.log_id = savedData.id; item.log_status = savedData.status }
    return true
  } catch (err: any) { showToast('AI Failed: ' + err.message, 'error'); return false } finally { generatingId.value = null }
}

async function cancelOrDeleteLog(item: any) {
  try {
    if (item.log_id) {
      const { error } = await supabase.schema('threads').from('auto_reply_logs').delete().eq('id', item.log_id)
      if (error) throw error
    } else if (item.id) {
      await supabase.schema('threads').from('auto_reply_logs').delete().eq('reply_id', item.id)
    }
    item.log_id = null
    item.draftText = ''
    item.draft_mode = null
    item.log_status = 'unprocessed'
    if (currentAccountId.value) {
      writeSwrCache(`inbox_${currentAccountId.value}`, repliesData.value)
    }
    showToast('Draft / history berhasil dibatalkan & dihapus.', 'info')
  } catch (err: any) {
    showToast('Gagal menghapus: ' + (err.message || 'Unknown error'), 'error')
  }
}

async function skipReply(item: any) {
  item.log_status = 'skipped'
  try {
    const savedData = await safeSaveLog({ account_id: item.account_id, reply_id: item.id, status: 'skipped', final_text: item.draftText || 'Ignored' })
    if (savedData) item.log_id = savedData.id
    return true
  } catch (err: any) { return false }
}

async function approveAndPublish(item: any) {
  approvingId.value = item.id
  try {
    const res = await fetch('https://api.ixiera.online/api/v1/leads/publish-reply', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ account_id: item.account_id, threads_reply_id: item.threads_reply_id, text: item.draftText, log_id: item.log_id })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Failed to publish')

    const savedData = await safeSaveLog({ account_id: item.account_id, reply_id: item.id, status: 'sent', final_text: item.draftText })
    if (savedData) item.log_id = savedData.id
    item.log_status = 'sent'
    return true
  } catch (err: any) { showToast('Publish failed: ' + err.message, 'error'); return false } finally { approvingId.value = null }
}

async function handleBulkGenerate() {
  const items = currentReplies.value.filter(r => selectedIds.value.has(r.id) && r.auto_reply_eligible && r.text)
  if (items.length === 0) { showToast('No valid comments selected.', 'error'); return }
  isBulkProcessing.value = true
  let count = 0
  try {
    for (const item of items) { if (await generateAIDraft(item)) count++; await new Promise(r => setTimeout(r, 1000)) }
    showToast(`Generated drafts for ${count} comments.`, 'success')
    selectedIds.value.clear()
  } finally { isBulkProcessing.value = false }
}

async function handleBulkIgnore() {
  const items = currentReplies.value.filter(r => selectedIds.value.has(r.id))
  if (items.length === 0) return
  askConfirm({
    title: t('comments.confirm_ignore_title'), message: t('comments.confirm_ignore_msg', { n: items.length }), confirmText: t('comments.ignore'),
    onConfirm: async () => {
      isBulkProcessing.value = true
      try {
        for (const item of items) await skipReply(item)
        showToast(`Ignored comments.`, 'info')
        selectedIds.value.clear(); await fetchReplies()
      } finally { isBulkProcessing.value = false }
    }
  })
}

async function handleBulkPublish() {
  const items = currentReplies.value.filter(r => selectedIds.value.has(r.id) && r.draftText)
  if (items.length === 0) { showToast('No comments with draft text selected.', 'error'); return }
  askConfirm({
    title: t('comments.confirm_publish_title'), message: t('comments.confirm_publish_msg', { n: items.length }), confirmText: t('comments.publish'),
    onConfirm: async () => {
      isBulkProcessing.value = true
      try {
        for (const item of items) { await approveAndPublish(item); await new Promise(r => setTimeout(r, 2000)) }
        showToast(`Published replies!`, 'success')
        selectedIds.value.clear(); await fetchReplies()
      } finally { isBulkProcessing.value = false }
    }
  })
}

async function resolveInboxAccountId() {
  if (currentAccountId.value) return currentAccountId.value
  const acc = await accountStore.ensureActiveAccount()
  if (!acc?.id) throw new Error('Akun Threads belum terhubung')
  currentAccountId.value = acc.id
  return acc.id
}

async function fetchMentions(notifyOnError = false) {
  loadingMentions.value = true
  try {
    const accId = await resolveInboxAccountId()
    const res = await fetch(`https://api.ixiera.online/api/v1/threads-extra/mentions?account_id=${accId}&limit=25`)
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal memuat mentions')
    mentionsList.value = (data.mentions || []).map((item: any) => ({
      ...item,
      draftText: '',
      replied: false,
    }))
  } catch (err: any) {
    if (notifyOnError) showToast(err.message || 'Gagal memuat mentions', 'error')
  } finally {
    loadingMentions.value = false
  }
}

async function switchToMentions() {
  activeTab.value = 'mentions'
  if (mentionsList.value.length === 0) {
    await fetchMentions(true)
  }
}

async function generateMentionDraft(m: any) {
  generatingMentionId.value = m.id
  try {
    const accId = await resolveInboxAccountId()
    const res = await fetch('https://api.ixiera.online/api/v1/threads-extra/mentions/generate-reply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        mention_text: m.text || '',
        author_username: m.username || 'user',
        provider: aiProvider.value,
        model_name: aiModel.value || undefined,
      }),
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal generate AI reply')
    m.draftText = data.reply_text || ''
  } catch (err: any) {
    showToast(err.message || 'Gagal generate balasan mention', 'error')
  } finally {
    generatingMentionId.value = null
  }
}

async function sendMentionReply(m: any) {
  if (!m.draftText?.trim()) return
  sendingMentionId.value = m.id
  try {
    const accId = await resolveInboxAccountId()
    const res = await fetch('https://api.ixiera.online/api/v1/threads-extra/mentions/reply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        account_id: accId,
        mention_media_id: m.id,
        reply_text: m.draftText.trim(),
      }),
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal membalas mention')
    m.replied = true
    m.draftText = ''
    showToast('Balasan mention terkirim ke Threads!', 'success')
  } catch (err: any) {
    showToast(err.message || 'Gagal mengirim balasan mention', 'error')
  } finally {
    sendingMentionId.value = null
  }
}

onMounted(() => {
  fetchReplies()
  fetchMentions(false)
})
onUnmounted(() => {
  if (cooldownInterval) clearInterval(cooldownInterval)
})
</script>

<template>
  <Transition name="fs-fade">
    <div
      v-if="open"
      class="fixed inset-0 z-50 theme-bg theme-text flex flex-col"
    >
      <!-- TOP HEADER -->
      <header class="px-4 md:px-6 py-3.5 border-b theme-border theme-bg-sec flex items-center justify-between gap-3">
        <div class="flex items-center gap-3 min-w-0">
          <button
            type="button"
            @click="$emit('new-session')"
            class="px-3 py-1.5 rounded-lg border theme-border theme-bg text-xs font-semibold hover:bg-zinc-500/10 transition shrink-0"
          >
            + Sesi Baru
          </button>
          <div class="min-w-0">
            <h2 class="text-sm font-bold tracking-tight truncate">
              Ixiera AI Assistant · @{{ account?.username || 'account' }}
            </h2>
            <p class="text-[11px] font-mono theme-text-muted truncate">
              Saldo: {{ Number(context?.credit_balance ?? account?.credit_balance ?? 0).toLocaleString('id-ID') }} tokens · Antrean: {{ context?.queue_count ?? 0 }} post
            </p>
          </div>
        </div>

        <button
          type="button"
          @click="$emit('close')"
          class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 transition shrink-0"
        >
          Tutup
        </button>
      </header>

      <!-- FEEDBACK BANNER -->
      <div
        v-if="feedback"
        class="mx-4 md:mx-6 mt-3 px-3.5 py-2 rounded-lg border theme-border theme-bg-sec text-xs flex items-center justify-between"
      >
        <span>{{ feedback }}</span>
        <button type="button" @click="$emit('clear-feedback')" class="text-[11px] font-semibold underline">Tutup</button>
      </div>

      <!-- FULL SCREEN WORKSPACE BODY -->
      <div class="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12">
        <!-- LEFT SIDEBAR: SESSIONS & LIVE DATA SNAPSHOT (DESKTOP FULL WORKSPACE) -->
        <aside class="hidden lg:flex lg:col-span-4 xl:col-span-3 border-r theme-border flex-col overflow-y-auto p-4 space-y-5 theme-bg-sec/50">
          <!-- SESI CHAT -->
          <div class="space-y-2">
            <div class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">Riwayat Sesi</div>
            <div v-if="(context?.sessions || []).length === 0" class="text-xs theme-text-muted">
              Belum ada sesi tersimpan.
            </div>
            <div class="space-y-1">
              <button
                v-for="s in (context?.sessions || []).slice(0, 8)"
                :key="s.id"
                type="button"
                @click="$emit('select-session', s.id)"
                class="w-full text-left px-3 py-2 rounded-lg border text-xs truncate transition"
                :class="s.id === activeSessionId ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white font-semibold' : 'theme-border theme-bg hover:bg-zinc-500/10'"
              >
                {{ s.title }}
              </button>
            </div>
          </div>

          <!-- RINGKASAN ANTREAN -->
          <div class="space-y-2 pt-3 border-t theme-border">
            <div class="flex items-center justify-between">
              <span class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">Antrean Terdekat</span>
              <span class="text-[11px] font-mono font-semibold">{{ context?.queue_count ?? 0 }}</span>
            </div>
            <div v-if="(context?.queue_preview || []).length === 0" class="text-xs theme-text-muted">
              Antrean kosong.
            </div>
            <div
              v-for="q in (context?.queue_preview || []).slice(0, 4)"
              :key="q.id"
              class="p-2.5 rounded-lg border theme-border theme-bg space-y-1"
            >
              <div class="text-[10px] font-mono theme-text-muted">{{ q.time_wib }}</div>
              <p class="text-[11px] line-clamp-2">{{ q.snippet }}</p>
            </div>
          </div>

          <!-- KNOWLEDGE BASE & LOG -->
          <div class="space-y-2 pt-3 border-t theme-border">
            <div class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">Knowledge Base</div>
            <div v-if="(context?.kb_titles || []).length === 0" class="text-xs theme-text-muted">
              Belum ada dokumen KB.
            </div>
            <div v-else class="flex flex-wrap gap-1.5">
              <span
                v-for="t in context.kb_titles"
                :key="t"
                class="text-[10px] font-mono px-2 py-0.5 rounded border theme-border theme-bg"
              >
                {{ t }}
              </span>
            </div>
          </div>

          <div class="space-y-2 pt-3 border-t theme-border">
            <div class="text-[11px] font-mono uppercase tracking-wider theme-text-muted">Log Agent Terakhir</div>
            <div
              v-for="(l, i) in (context?.recent_logs || []).slice(0, 4)"
              :key="i"
              class="text-[11px] p-2 rounded-lg border theme-border theme-bg space-y-0.5"
            >
              <div class="font-medium truncate">{{ l.summary }}</div>
              <div class="text-[10px] font-mono theme-text-muted">-{{ Number(l.tokens_used || 0).toLocaleString('id-ID') }} tok</div>
            </div>
          </div>
        </aside>

        <!-- RIGHT / MAIN CHAT WORKSPACE -->
        <main class="lg:col-span-8 xl:col-span-9 flex flex-col min-h-0">
          <AssistantChatStream
            :messages="messages"
            :sending="sending"
            :mode="mode"
            :executing-msg-id="executingMsgId"
            @send="(txt) => $emit('send', txt)"
            @update:mode="(val) => $emit('update:mode', val)"
            @execute-action="(ev) => $emit('execute-action', ev)"
            @cancel-action="(id) => $emit('cancel-action', id)"
          />
        </main>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import AssistantChatStream from './AssistantChatStream.vue'

defineProps<{
  open: boolean
  account: any
  context: any
  sessions?: any[]
  activeSessionId: string | null
  messages: any[]
  sending: boolean
  mode: string
  executingMsgId: string | null
  feedback: string
}>()

defineEmits<{
  (e: 'close'): void
  (e: 'new-session'): void
  (e: 'select-session', id: string): void
  (e: 'send', text: string): void
  (e: 'update:mode', val: string): void
  (e: 'execute-action', ev: { messageId: string; action: any }): void
  (e: 'cancel-action', messageId: string): void
  (e: 'clear-feedback'): void
}>()
</script>

<style scoped>
.fs-fade-enter-active,
.fs-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.22s cubic-bezier(0.16, 1, 0.3, 1);
}
.fs-fade-enter-from,
.fs-fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>

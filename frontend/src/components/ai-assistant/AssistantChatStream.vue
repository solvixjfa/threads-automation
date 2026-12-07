<template>
  <div class="flex flex-col h-full min-h-0">
    <!-- TOP BAR: MODE TOKEN & QUICK PROMPTS -->
    <div class="px-4 py-2.5 border-b theme-border flex flex-wrap items-center justify-between gap-2 theme-bg-sec">
      <div class="flex items-center gap-1.5">
        <span class="text-[11px] theme-text-muted mr-1">Mode:</span>
        <button
          v-for="m in ['hemat', 'seimbang', 'maksimal']"
          :key="m"
          type="button"
          @click="$emit('update:mode', m)"
          class="px-2.5 py-1 rounded-md border text-[11px] font-semibold capitalize transition"
          :class="mode === m ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white' : 'theme-border theme-bg'"
        >
          {{ m }}
        </button>
      </div>

      <div class="flex items-center gap-1.5 overflow-x-auto">
        <button
          v-for="qp in quickPrompts"
          :key="qp"
          type="button"
          @click="sendQuick(qp)"
          class="px-2.5 py-1 rounded-md border theme-border theme-bg text-[11px] hover:bg-zinc-500/10 transition whitespace-nowrap"
        >
          {{ qp }}
        </button>
      </div>
    </div>

    <!-- MESSAGES LIST -->
    <div ref="scrollBox" class="flex-1 overflow-y-auto p-4 space-y-3">
      <div v-if="messages.length === 0" class="h-full flex flex-col items-center justify-center text-center px-6 py-12 space-y-2">
        <div class="w-10 h-10 rounded-full border theme-border flex items-center justify-center">
          <svg class="w-4 h-4 theme-text-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
          </svg>
        </div>
        <p class="text-xs font-semibold">Asisten Data & Aksi Akun</p>
        <p class="text-[11px] theme-text-muted max-w-sm">
          Tanyakan status antrean jadwal, Knowledge Base, saldo token, riwayat log, atau minta eksekusi jadwal & bulk post langsung.
        </p>
      </div>

      <div
        v-for="m in messages"
        :key="m.id"
        class="flex flex-col"
        :class="m.role === 'user' ? 'items-end' : 'items-start'"
      >
        <div
          class="max-w-[90%] md:max-w-[75%] rounded-xl px-3.5 py-2.5 text-xs leading-relaxed border"
          :class="
            m.role === 'user'
              ? 'bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 border-zinc-950 dark:border-white'
              : 'theme-bg-sec theme-text theme-border'
          "
        >
          <div class="whitespace-pre-wrap break-words">{{ m.content }}</div>

          <AssistantActionCard
            v-if="m.role === 'assistant' && m.action_payload"
            :action="m.action_payload"
            :status="m.action_status || 'pending'"
            :busy="executingMsgId === m.id"
            @confirm="(act) => $emit('execute-action', { messageId: m.id, action: act })"
            @cancel="$emit('cancel-action', m.id)"
          />
        </div>

        <div v-if="m.role === 'assistant' && m.tokens_used" class="text-[10px] font-mono theme-text-muted mt-1 px-1">
          -{{ Number(m.tokens_used).toLocaleString('id-ID') }} tokens
        </div>
      </div>

      <div v-if="sending" class="flex items-start">
        <div class="px-3.5 py-2.5 rounded-xl border theme-border theme-bg-sec inline-flex items-center gap-2 text-xs theme-text-muted">
          <svg class="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12a9 9 0 1 1-6.219-8.56" />
          </svg>
          <span>Membaca konteks & menyusun respons...</span>
        </div>
      </div>
    </div>

    <!-- INPUT BAR -->
    <form @submit.prevent="submitForm" class="p-3.5 border-t theme-border theme-bg-sec flex items-end gap-2">
      <textarea
        v-model="draftInput"
        rows="2"
        :disabled="sending"
        placeholder="Ketik perintah atau pertanyaan (contoh: cek antrean besok atau buatkan & jadwalkan 1 post tentang validasi produk)..."
        class="flex-1 rounded-lg border theme-border theme-bg px-3 py-2 text-xs leading-relaxed focus:outline-none focus:ring-1 focus:ring-zinc-900 dark:focus:ring-zinc-100 resize-none"
        @keydown.enter.exact.prevent="submitForm"
      ></textarea>
      <button
        type="submit"
        :disabled="sending || !draftInput.trim()"
        class="px-4 py-2.5 rounded-lg bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 text-xs font-semibold hover:opacity-90 disabled:opacity-40 transition shrink-0"
      >
        Kirim
      </button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import AssistantActionCard from './AssistantActionCard.vue'

const props = defineProps<{
  messages: any[]
  sending: boolean
  mode: string
  executingMsgId: string | null
}>()

const emit = defineEmits<{
  (e: 'send', text: string): void
  (e: 'update:mode', val: string): void
  (e: 'execute-action', data: { messageId: string; action: any }): void
  (e: 'cancel-action', messageId: string): void
}>()

const draftInput = ref('')
const scrollBox = ref<HTMLElement | null>(null)
const quickPrompts = [
  'Ringkas antrean & saldo token',
  'Cek Knowledge Base & log terbaru',
  'Buatkan 1 post edukasi founder',
]

function submitForm() {
  const txt = draftInput.value.trim()
  if (!txt || props.sending) return
  draftInput.value = ''
  emit('send', txt)
}

function sendQuick(txt: string) {
  if (props.sending) return
  emit('send', txt)
}

watch(
  () => props.messages.length,
  async () => {
    await nextTick()
    if (scrollBox.value) {
      scrollBox.value.scrollTop = scrollBox.value.scrollHeight
    }
  }
)
</script>

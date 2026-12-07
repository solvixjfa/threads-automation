<template>
  <div class="flex flex-col h-full min-h-0">
    <!-- TOP BAR: SLASH COMMANDS / QUICK PROMPTS -->
    <div class="px-3.5 py-2 border-b theme-border flex items-center gap-1.5 overflow-x-auto theme-bg-sec shrink-0">
      <button
        v-for="cmd in slashCommands"
        :key="cmd.slash"
        type="button"
        @click="triggerSlash(cmd)"
        class="px-2.5 py-1 rounded-md border theme-border theme-bg text-[11px] font-mono hover:bg-zinc-500/10 transition whitespace-nowrap"
        :title="cmd.desc"
      >
        {{ cmd.slash }}
      </button>
    </div>

    <!-- MESSAGES LIST -->
    <div ref="scrollBox" class="flex-1 overflow-y-auto p-4 space-y-3">
      <!-- WELCOME CARD WHEN EMPTY -->
      <div v-if="messages.length === 0" class="rounded-xl border theme-border theme-bg-sec p-4 space-y-3">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg border theme-border theme-bg flex items-center justify-center shrink-0">
            <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1M5.6 18.4l2.1-2.1m8.6-8.6 2.1-2.1" />
              <circle cx="12" cy="12" r="2.5" />
            </svg>
          </div>
          <div>
            <p class="text-xs font-semibold">Halo! Selamat datang di Ixiera AI Agent</p>
            <p class="text-[11px] theme-text-muted">Asisten cerdas untuk kelola konten & akun Threads kamu.</p>
          </div>
        </div>

        <div class="text-[11px] theme-text-muted leading-relaxed space-y-1">
          <p class="font-semibold theme-text">Fungsi yang bisa kamu jalankan di sini:</p>
          <ul class="list-disc pl-4 space-y-0.5">
            <li>Cek sisa saldo token, status antrean jadwal, & riwayat log posting.</li>
            <li>Baca & manfaatkan isi <span class="font-medium theme-text">Knowledge Base</span> akun.</li>
            <li>Buat, jadwalkan 1 post, atau jalankan <span class="font-medium theme-text">Bulk Generate</span> langsung dari chat.</li>
          </ul>
        </div>

        <div class="pt-1 border-t theme-border space-y-1.5">
          <p class="text-[10px] uppercase tracking-wider font-semibold theme-text-muted">Perintah Cepat (Slash / Chat Biasa)</p>
          <div class="grid grid-cols-1 gap-1.5">
            <button
              v-for="cmd in slashCommands"
              :key="cmd.slash"
              type="button"
              @click="triggerSlash(cmd)"
              class="w-full text-left px-2.5 py-1.5 rounded-lg border theme-border theme-bg hover:bg-zinc-500/10 transition flex items-center justify-between gap-2"
            >
              <span class="text-[11px] font-mono font-semibold">{{ cmd.slash }}</span>
              <span class="text-[11px] theme-text-muted truncate">{{ cmd.desc }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- CHAT HISTORY -->
      <div
        v-for="m in messages"
        :key="m.id"
        class="flex flex-col"
        :class="m.role === 'user' ? 'items-end' : 'items-start'"
      >
        <div
          class="max-w-[90%] rounded-xl px-3.5 py-2.5 text-xs leading-relaxed border"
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

        <div v-if="m.role === 'assistant'" class="text-[10px] font-mono theme-text-muted mt-1 px-1 flex items-center gap-2">
          <span v-if="m.model_used || activeModel">{{ m.model_used || activeModel }}</span>
          <span v-if="m.tokens_used">· -{{ Number(m.tokens_used).toLocaleString('id-ID') }} tokens</span>
        </div>
      </div>

      <div v-if="sending" class="flex items-start">
        <div class="px-3.5 py-2.5 rounded-xl border theme-border theme-bg-sec inline-flex items-center gap-2 text-xs theme-text-muted">
          <svg class="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12a9 9 0 1 1-6.219-8.56" />
          </svg>
          <span>Menyusun respons ({{ activeModel || 'AI' }})...</span>
        </div>
      </div>
    </div>

    <!-- SLASH SUGGESTION POPOVER WHEN TYPING "/" -->
    <div v-if="filteredSlash.length > 0" class="mx-3.5 mb-1.5 rounded-lg border theme-border theme-bg-sec p-1.5 space-y-1 shadow-lg">
      <button
        v-for="cmd in filteredSlash"
        :key="cmd.slash"
        type="button"
        @click="selectSlashSuggestion(cmd)"
        class="w-full text-left px-2.5 py-1.5 rounded-md hover:bg-zinc-500/10 flex items-center justify-between gap-2 text-xs"
      >
        <span class="font-mono font-semibold">{{ cmd.slash }}</span>
        <span class="text-[11px] theme-text-muted truncate">{{ cmd.desc }}</span>
      </button>
    </div>

    <!-- INPUT BAR -->
    <form @submit.prevent="submitForm" class="p-3.5 border-t theme-border theme-bg-sec flex items-end gap-2 shrink-0">
      <textarea
        v-model="draftInput"
        rows="2"
        :disabled="sending"
        placeholder="Ketik / untuk perintah cepat atau tulis chat biasa (contoh: buatkan 1 post tentang validasi produk)..."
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
import { ref, computed, watch, nextTick } from 'vue'
import AssistantActionCard from './AssistantActionCard.vue'

const props = defineProps<{
  messages: any[]
  sending: boolean
  executingMsgId: string | null
  activeModel?: string
}>()

const emit = defineEmits<{
  (e: 'send', text: string): void
  (e: 'execute-action', data: { messageId: string; action: any }): void
  (e: 'cancel-action', messageId: string): void
}>()

interface SlashCmd {
  slash: string
  desc: string
  prompt: string
  autoSend: boolean
}

const slashCommands: SlashCmd[] = [
  { slash: '/ringkas', desc: 'Ringkas antrean jadwal & saldo token', prompt: 'Ringkas antrean jadwal & saldo token saat ini', autoSend: true },
  { slash: '/antrean', desc: 'Cek daftar postingan yang terjadwal', prompt: 'Cek status dan daftar antrean jadwal postingan terbaru', autoSend: true },
  { slash: '/kb', desc: 'Cek Knowledge Base & log aktivitas', prompt: 'Cek ringkasan Knowledge Base & log terbaru akun ini', autoSend: true },
  { slash: '/buat', desc: 'Buatkan & jadwalkan 1 post baru', prompt: '/buat topik: ', autoSend: false },
  { slash: '/bulk', desc: 'Generate banyak post ke antrean', prompt: '/bulk jumlah: 5, topik: ', autoSend: false },
  { slash: '/bantuan', desc: 'Lihat semua fungsi AI Agent', prompt: 'Jelaskan secara ringkas semua fungsi dan perintah yang bisa kamu lakukan untuk akun ini', autoSend: true },
]

const draftInput = ref('')
const scrollBox = ref<HTMLElement | null>(null)

const filteredSlash = computed(() => {
  const q = draftInput.value.trim().toLowerCase()
  if (!q.startsWith('/') || q.includes(' ')) return []
  return slashCommands.filter((c) => c.slash.startsWith(q))
})

function expandSlashText(raw: string): string {
  const trimmed = raw.trim()
  const exact = slashCommands.find((c) => c.slash === trimmed.toLowerCase())
  if (exact && exact.autoSend) return exact.prompt
  if (trimmed.toLowerCase().startsWith('/buat')) {
    const rest = trimmed.slice(5).trim()
    return rest ? `Buatkan dan jadwalkan 1 post Threads dengan detail: ${rest}` : 'Buatkan dan jadwalkan 1 post Threads yang relevan dengan Knowledge Base akun ini'
  }
  if (trimmed.toLowerCase().startsWith('/bulk')) {
    const rest = trimmed.slice(5).trim()
    return rest ? `Buatkan bulk post Threads dan jadwalkan ke antrean dengan detail: ${rest}` : 'Buatkan 5 post Threads secara bulk dan jadwalkan ke antrean'
  }
  return trimmed
}

function triggerSlash(cmd: SlashCmd) {
  if (props.sending) return
  if (cmd.autoSend) {
    emit('send', cmd.prompt)
  } else {
    draftInput.value = cmd.prompt
  }
}

function selectSlashSuggestion(cmd: SlashCmd) {
  if (cmd.autoSend) {
    draftInput.value = ''
    emit('send', cmd.prompt)
  } else {
    draftInput.value = cmd.prompt
  }
}

function submitForm() {
  const txt = draftInput.value.trim()
  if (!txt || props.sending) return
  draftInput.value = ''
  emit('send', expandSlashText(txt))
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

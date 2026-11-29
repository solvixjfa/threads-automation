<template>
  <Teleport to="body">
    <div v-if="lead" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
      <div class="card w-full sm:max-w-2xl rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] flex flex-col">
        <div class="flex items-center justify-between shrink-0">
          <div>
            <h3 class="text-base font-bold">Riwayat: @{{ lead.threads_handle }}</h3>
            <p class="text-[11px] theme-text-muted">Log percakapan tersimpan kronologis tanpa menimpa catatan lama.</p>
          </div>
          <button type="button" @click="$emit('close')" class="p-1.5 theme-text-muted hover:theme-text">
            <X class="w-5 h-5" />
          </button>
        </div>

        <div class="flex-1 overflow-y-auto space-y-5 pr-1">
          <form @submit.prevent="handleAdd" class="p-3.5 rounded-xl theme-bg-sec border theme-border space-y-3">
            <div class="text-xs font-bold uppercase tracking-wider">Catat Interaksi Baru</div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Tanggal & Jam</label>
                <input v-model="form.date_local" type="datetime-local" class="input w-full text-xs" required />
              </div>
              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Jenis Interaksi</label>
                <select v-model="form.interaction_type" class="input w-full text-xs">
                  <option v-for="it in INTERACTION_TYPES" :key="it" :value="it">{{ it }}</option>
                </select>
              </div>
            </div>

            <div>
              <label class="block text-[11px] font-bold theme-text-muted mb-1">Pesan yang Dikirim</label>
              <textarea v-model="form.message_sent" rows="2" placeholder="Pesan yang dikirim ke prospek..." class="input w-full text-xs"></textarea>
            </div>

            <div>
              <label class="block text-[11px] font-bold theme-text-muted mb-1">Respons Prospek</label>
              <textarea v-model="form.prospect_response" rows="2" placeholder="Balasan prospek (kosongkan jika belum dibalas)..." class="input w-full text-xs"></textarea>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Hasil Percakapan</label>
                <input v-model.trim="form.outcome_notes" type="text" placeholder="Kesimpulan obrolan..." class="input w-full text-xs" />
              </div>
              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Follow-up Berikutnya</label>
                <input v-model="form.next_followup_local" type="datetime-local" class="input w-full text-xs" />
              </div>
            </div>

            <div class="flex justify-end">
              <button type="submit" :disabled="saving" class="btn btn-primary btn-sm flex items-center gap-1.5">
                <Send class="w-3.5 h-3.5" />
                <span>{{ saving ? 'Menyimpan...' : 'Simpan Riwayat' }}</span>
              </button>
            </div>
          </form>

          <div class="space-y-2.5">
            <div class="text-xs font-bold uppercase tracking-wider theme-text-muted">
              Timeline ({{ interactions.length }})
            </div>

            <div v-if="loading" class="py-6 text-center text-xs theme-text-muted animate-pulse">
              Memuat riwayat...
            </div>
            <div v-else-if="interactions.length === 0" class="py-6 text-center text-xs theme-text-muted border theme-border rounded-xl">
              Belum ada riwayat interaksi untuk lead ini.
            </div>

            <div
              v-else
              v-for="item in interactions"
              :key="item.id"
              class="p-3.5 rounded-xl border theme-border theme-bg space-y-2 text-xs"
            >
              <div class="flex items-center justify-between gap-2">
                <div class="flex items-center gap-2">
                  <span class="font-bold px-2 py-0.5 rounded bg-[var(--accent)] text-[var(--accent-text)] text-[10px]">
                    {{ item.interaction_type }}
                  </span>
                  <span class="theme-text-muted text-[11px]">{{ formatDateTime(item.interaction_date) }}</span>
                </div>
                <button type="button" @click="$emit('delete-item', item)" class="theme-text-muted hover:text-red-500 p-1">
                  <Trash2 class="w-3.5 h-3.5" />
                </button>
              </div>

              <div v-if="item.message_sent" class="p-2.5 rounded theme-bg-sec whitespace-pre-line">
                <span class="font-bold text-[10px] uppercase theme-text-muted block mb-0.5">Dikirim:</span>
                {{ item.message_sent }}
              </div>

              <div v-if="item.prospect_response" class="p-2.5 rounded border theme-border whitespace-pre-line">
                <span class="font-bold text-[10px] uppercase text-emerald-500 block mb-0.5">Respons Prospek:</span>
                {{ item.prospect_response }}
              </div>

              <div v-if="item.outcome_notes">
                <span class="font-bold theme-text-muted">Hasil:</span> {{ item.outcome_notes }}
              </div>

              <div v-if="item.next_followup_at" class="text-[11px] text-amber-500 font-bold">
                Jadwal FU: {{ formatDateTime(item.next_followup_at) }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { X, Send, Trash2 } from 'lucide-vue-next'
import {
  type CrmLead,
  type CrmInteraction,
  INTERACTION_TYPES,
  toLocalDatetimeInput,
  fromLocalDatetimeInput,
  formatDateTime,
} from './crmPlatforms'

const props = defineProps<{
  lead: CrmLead | null
  interactions: CrmInteraction[]
  loading: boolean
  saving: boolean
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'add', payload: {
    interaction_date: string
    interaction_type: string
    message_sent: string
    prospect_response: string
    outcome_notes: string
    next_followup_at: string | null
    next_followup_local: string
  }): void
  (e: 'delete-item', item: CrmInteraction): void
}>()

const form = ref({
  date_local: '',
  interaction_type: 'DM',
  message_sent: '',
  prospect_response: '',
  outcome_notes: '',
  next_followup_local: '',
})

watch(
  () => props.lead,
  (val) => {
    if (!val) return
    form.value = {
      date_local: toLocalDatetimeInput(new Date().toISOString()),
      interaction_type: 'DM',
      message_sent: '',
      prospect_response: '',
      outcome_notes: '',
      next_followup_local: toLocalDatetimeInput(val.next_followup_at),
    }
  }
)

function handleAdd() {
  if (!props.lead || props.saving) return
  emit('add', {
    interaction_date: fromLocalDatetimeInput(form.value.date_local) || new Date().toISOString(),
    interaction_type: form.value.interaction_type,
    message_sent: form.value.message_sent.trim(),
    prospect_response: form.value.prospect_response.trim(),
    outcome_notes: form.value.outcome_notes,
    next_followup_at: fromLocalDatetimeInput(form.value.next_followup_local),
    next_followup_local: form.value.next_followup_local,
  })
  form.value.message_sent = ''
  form.value.prospect_response = ''
  form.value.outcome_notes = ''
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
      <div class="card w-full sm:max-w-lg rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] overflow-y-auto">
        <div class="flex items-center justify-between">
          <h3 class="text-base font-bold">
            {{ editingLead ? `Edit @${editingLead.threads_handle}` : 'Tambah Lead Baru' }}
          </h3>
          <button type="button" @click="$emit('close')" class="p-1.5 theme-text-muted hover:theme-text">
            <X class="w-5 h-5" />
          </button>
        </div>

        <form @submit.prevent="handleSubmit" class="space-y-3">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Platform</label>
              <select
                v-model="form.platform"
                @change="form.outreach_channel = getPlatformConfig(form.platform).defaultChannel"
                class="input w-full text-sm font-bold"
              >
                <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
              </select>
            </div>
            <div class="sm:col-span-2">
              <label class="block text-xs font-bold mb-1">Link Profil atau @Username *</label>
              <input
                v-model.trim="form.urlOrHandle"
                type="text"
                placeholder="@username atau link profil sosmed..."
                class="input w-full text-sm"
                required
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Outreach Channel</label>
              <select v-model="form.outreach_channel" class="input w-full text-sm">
                <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold mb-1">Interest Level</label>
              <select v-model="form.interest_level" class="input w-full text-sm">
                <option v-for="lvl in INTEREST_OPTIONS" :key="lvl" :value="lvl">{{ lvl }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Status Komunikasi</label>
              <select v-model="form.comm_status" class="input w-full text-sm">
                <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold mb-1">Status Konversi</label>
              <select v-model="form.conversion_status" class="input w-full text-sm">
                <option v-for="cv in CONV_STATUS_OPTIONS" :key="cv" :value="cv">{{ cv }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Jadwal Follow-up</label>
              <div class="flex gap-1.5">
                <input v-model="form.next_followup_local" type="datetime-local" class="input w-full text-xs" />
                <button
                  v-if="form.next_followup_local"
                  type="button"
                  @click="form.next_followup_local = ''"
                  class="btn btn-secondary btn-sm px-2 text-xs"
                >
                  Clear
                </button>
              </div>
            </div>
            <div>
              <label class="block text-xs font-bold mb-1">Niche / Industry</label>
              <input v-model.trim="form.niche" type="text" placeholder="Kreator, Skincare, UMKM..." class="input w-full text-sm" />
            </div>
          </div>

          <div>
            <label class="block text-xs font-bold mb-1">Pain Point</label>
            <input v-model.trim="form.pain_point" type="text" placeholder="Masalah utama yang mereka hadapi..." class="input w-full text-sm" />
          </div>

          <div>
            <label class="block text-xs font-bold mb-1">Next Action</label>
            <input v-model.trim="form.next_action" type="text" placeholder="Langkah tindak lanjut berikutnya..." class="input w-full text-sm" />
          </div>

          <div>
            <label class="block text-xs font-bold mb-1">Catatan Lead</label>
            <textarea v-model="form.notes" rows="2" class="input w-full text-sm"></textarea>
          </div>

          <div class="flex justify-end gap-2 pt-2">
            <button type="button" @click="$emit('close')" class="btn btn-secondary btn-sm">Batal</button>
            <button type="submit" :disabled="saving" class="btn btn-primary btn-sm">
              {{ saving ? 'Menyimpan...' : 'Simpan' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { X } from 'lucide-vue-next'
import { useNotify } from '../../../composables/useNotify'
import {
  type PlatformKey,
  type CrmLead,
  PLATFORMS,
  CHANNEL_OPTIONS,
  INTEREST_OPTIONS,
  COMM_STATUS_OPTIONS,
  CONV_STATUS_OPTIONS,
  getPlatformConfig,
  detectLeadPlatform,
  parseSocialInput,
  toLocalDatetimeInput,
  fromLocalDatetimeInput,
} from './crmPlatforms'

const props = defineProps<{
  open: boolean
  editingLead: CrmLead | null
  defaultPlatform: PlatformKey
  saving: boolean
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'submit', payload: {
    handle: string
    url: string
    outreach_channel: string
    niche: string
    pain_point: string
    interest_level: string
    comm_status: string
    conversion_status: string
    next_followup_at: string | null
    next_action: string
    notes: string
  }): void
}>()

const { showToast } = useNotify()

const form = ref({
  platform: 'threads' as PlatformKey,
  urlOrHandle: '',
  outreach_channel: 'Threads DM',
  niche: '',
  pain_point: '',
  interest_level: 'Medium',
  comm_status: 'Contacted',
  conversion_status: 'Potential',
  next_followup_local: '',
  next_action: '',
  notes: '',
})

watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) return
    if (props.editingLead) {
      const lead = props.editingLead
      form.value = {
        platform: detectLeadPlatform(lead),
        urlOrHandle: lead.threads_url || `@${lead.threads_handle}`,
        outreach_channel: lead.outreach_channel || getPlatformConfig(detectLeadPlatform(lead)).defaultChannel,
        niche: lead.niche || '',
        pain_point: lead.pain_point || '',
        interest_level: lead.interest_level || 'Medium',
        comm_status: lead.comm_status || 'Contacted',
        conversion_status: lead.conversion_status || 'Potential',
        next_followup_local: toLocalDatetimeInput(lead.next_followup_at),
        next_action: lead.next_action || '',
        notes: lead.notes || '',
      }
    } else {
      const cfg = getPlatformConfig(props.defaultPlatform)
      form.value = {
        platform: cfg.key,
        urlOrHandle: '',
        outreach_channel: cfg.defaultChannel,
        niche: '',
        pain_point: '',
        interest_level: 'Medium',
        comm_status: 'Contacted',
        conversion_status: 'Potential',
        next_followup_local: '',
        next_action: '',
        notes: '',
      }
    }
  }
)

function handleSubmit() {
  if (!form.value.urlOrHandle) return
  const { handle, url } = parseSocialInput(form.value.urlOrHandle, form.value.platform)
  if (!handle) {
    showToast('Format link atau username tidak valid', 'error')
    return
  }
  emit('submit', {
    handle,
    url,
    outreach_channel: form.value.outreach_channel,
    niche: form.value.niche,
    pain_point: form.value.pain_point,
    interest_level: form.value.interest_level,
    comm_status: form.value.comm_status,
    conversion_status: form.value.conversion_status,
    next_followup_at: fromLocalDatetimeInput(form.value.next_followup_local),
    next_action: form.value.next_action,
    notes: form.value.notes,
  })
}
</script>

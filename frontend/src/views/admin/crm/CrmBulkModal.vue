<template>
  <Teleport to="body">
    <div v-if="open" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
      <div class="card w-full sm:max-w-lg rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] overflow-y-auto">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-base font-bold">Bulk Input Username</h3>
            <p class="text-[11px] theme-text-muted">Pilih platform tujuan lalu tempel daftar @username atau link profil.</p>
          </div>
          <button type="button" @click="$emit('close')" class="p-1.5 theme-text-muted hover:theme-text">
            <X class="w-5 h-5" />
          </button>
        </div>

        <form @submit.prevent="handleSubmit" class="space-y-3">
          <div>
            <label class="block text-xs font-bold mb-1">Platform Tujuan *</label>
            <div class="grid grid-cols-3 sm:grid-cols-5 gap-1.5">
              <button
                v-for="pl in PLATFORMS"
                :key="pl.key"
                type="button"
                @click="selectPlatform(pl.key)"
                class="px-2.5 py-1.5 rounded-lg text-xs font-bold border text-center transition"
                :class="form.platform === pl.key
                  ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
                  : 'theme-bg-sec theme-border theme-text-muted hover:theme-text'"
              >
                {{ pl.label }}
              </button>
            </div>
          </div>

          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-xs font-bold">Daftar Username / Link *</label>
              <span class="text-[11px] font-bold text-emerald-500">
                {{ parsed.total }} unik ({{ parsed.newItems.length }} baru, {{ parsed.existingItems.length }} sudah ada)
              </span>
            </div>
            <textarea
              v-model="form.rawText"
              rows="5"
              placeholder="@username1&#10;@username2&#10;atau pisahkan dengan koma / spasi..."
              class="input w-full text-xs font-mono"
              required
            ></textarea>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Set Status Komunikasi</label>
              <select v-model="form.comm_status" class="input w-full text-xs font-bold">
                <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold mb-1">Outreach Channel</label>
              <select v-model="form.outreach_channel" class="input w-full text-xs">
                <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold mb-1">Jadwal Follow-up</label>
              <select v-model.number="form.followupDays" class="input w-full text-xs">
                <option :value="0">Tanpa Jadwal FU</option>
                <option :value="2">+2 Hari dari sekarang</option>
                <option :value="3">+3 Hari dari sekarang</option>
                <option :value="5">+5 Hari dari sekarang</option>
                <option :value="7">+7 Hari dari sekarang</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold mb-1">Niche / Tag Batch (Opsional)</label>
              <input v-model.trim="form.niche" type="text" placeholder="Contoh: Skincare, Batch IG" class="input w-full text-xs" />
            </div>
          </div>

          <div>
            <label class="block text-xs font-bold mb-1">Catatan Batch (Opsional)</label>
            <input v-model.trim="form.notes" type="text" placeholder="Contoh: Cold DM batch 1" class="input w-full text-xs" />
          </div>

          <label class="flex items-center gap-2 p-2.5 rounded-xl border theme-border theme-bg-sec cursor-pointer text-xs">
            <input v-model="form.updateExisting" type="checkbox" class="rounded" />
            <span>Update status & platform jika username sudah ada di CRM ({{ parsed.existingItems.length }} akun)</span>
          </label>

          <div class="flex justify-end gap-2 pt-2">
            <button type="button" @click="$emit('close')" class="btn btn-secondary btn-sm">Batal</button>
            <button type="submit" :disabled="saving || parsed.total === 0" class="btn btn-primary btn-sm px-4 font-bold">
              {{ saving ? 'Memproses...' : `Proses ${parsed.total} Username (${activePlatformLabel})` }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { X } from 'lucide-vue-next'
import {
  type PlatformKey,
  type CrmLead,
  PLATFORMS,
  CHANNEL_OPTIONS,
  COMM_STATUS_OPTIONS,
  getPlatformConfig,
  parseSocialInput,
} from './crmPlatforms'

const props = defineProps<{
  open: boolean
  defaultPlatform: PlatformKey
  existingLeads: CrmLead[]
  saving: boolean
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'submit', payload: {
    platform: PlatformKey
    newItems: { handle: string; url: string }[]
    existingItems: CrmLead[]
    comm_status: string
    outreach_channel: string
    interest_level: string
    followupDays: number
    niche: string
    notes: string
    updateExisting: boolean
  }): void
}>()

const form = ref({
  platform: 'threads' as PlatformKey,
  rawText: '',
  comm_status: 'No Response',
  outreach_channel: 'Threads DM',
  interest_level: 'Medium',
  followupDays: 0,
  niche: '',
  notes: '',
  updateExisting: true,
})

function selectPlatform(key: PlatformKey) {
  form.value.platform = key
  form.value.outreach_channel = getPlatformConfig(key).defaultChannel
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      form.value.rawText = ''
      selectPlatform(props.defaultPlatform)
    }
  }
)

const activePlatformLabel = computed(() => getPlatformConfig(form.value.platform).label)

const parsed = computed(() => {
  const tokens = form.value.rawText.split(/[\s,;]+/).map(t => t.trim()).filter(Boolean)
  const seen = new Set<string>()
  const newItems: { handle: string; url: string }[] = []
  const existingItems: CrmLead[] = []

  for (const tok of tokens) {
    const { handle, url } = parseSocialInput(tok, form.value.platform)
    if (!handle || !/^[a-z0-9._-]+$/.test(handle) || seen.has(handle)) continue
    seen.add(handle)
    const found = props.existingLeads.find(l => l.threads_handle === handle)
    if (found) existingItems.push(found)
    else newItems.push({ handle, url })
  }
  return { newItems, existingItems, total: newItems.length + existingItems.length }
})

function handleSubmit() {
  if (parsed.value.total === 0 || props.saving) return
  emit('submit', {
    platform: form.value.platform,
    newItems: parsed.value.newItems,
    existingItems: parsed.value.existingItems,
    comm_status: form.value.comm_status,
    outreach_channel: form.value.outreach_channel,
    interest_level: form.value.interest_level,
    followupDays: form.value.followupDays,
    niche: form.value.niche,
    notes: form.value.notes,
    updateExisting: form.value.updateExisting,
  })
}
</script>

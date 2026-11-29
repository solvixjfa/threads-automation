<template>
  <div class="card p-4 space-y-3" :class="{ 'border-[var(--accent)]': selected }">
    <div class="flex items-start justify-between gap-2">
      <div class="flex items-start gap-2.5 min-w-0">
        <input
          type="checkbox"
          :checked="selected"
          @change="$emit('toggle-select', lead.id)"
          class="mt-1.5 rounded shrink-0 cursor-pointer"
          aria-label="Pilih lead"
        />
        <div class="min-w-0 space-y-1">
          <div class="flex items-center gap-1.5 flex-wrap">
            <a
              :href="lead.threads_url"
              target="_blank"
              rel="noopener noreferrer"
              class="font-bold text-base hover:underline inline-flex items-center gap-1"
            >
              @{{ lead.threads_handle }}
              <ExternalLink class="w-3.5 h-3.5 theme-text-muted" />
            </a>

            <span
              class="text-[10px] font-bold px-1.5 py-0.5 rounded border"
              :class="platformCfg.badgeClass"
            >
              {{ platformCfg.label }}
            </span>

            <span class="text-[10px] font-bold px-2 py-0.5 rounded theme-bg-sec border theme-border">
              {{ lead.outreach_channel || platformCfg.defaultChannel }}
            </span>

            <span class="text-[10px] font-bold px-2 py-0.5 rounded" :class="interestClass">
              {{ lead.interest_level || 'Medium' }}
            </span>

            <span v-if="lead.niche" class="text-[10px] px-2 py-0.5 rounded theme-bg-sec theme-text-muted">
              {{ lead.niche }}
            </span>
          </div>

          <div v-if="ixieraUser" class="flex items-center gap-1.5 flex-wrap pt-0.5">
            <span class="text-[10px] font-bold px-2 py-0.5 rounded border" :class="ixieraBadgeClass">
              App: {{ formatIxieraPlan(ixieraUser.plan) }} ({{ ixieraUser.account_count }}/{{ getQuotaLimit(ixieraUser.plan, ixieraUser.role) }} akun)
            </span>
            <span v-if="ixieraUser.sibling_handles.length > 0" class="text-[10px] theme-text-muted">
              Akun lain: {{ ixieraUser.sibling_handles.map(h => '@' + h).join(', ') }}
            </span>
            <button
              v-if="suggestedConv"
              type="button"
              @click="$emit('update-field', lead, 'conversion_status', suggestedConv)"
              class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500 text-white hover:opacity-90 transition"
            >
              Sync -> {{ suggestedConv }}
            </button>
          </div>

          <div class="flex flex-wrap items-center gap-2 text-[11px] theme-text-muted">
            <span>Update: {{ formatRelativeTime(lead.last_contacted_at) }}</span>
            <span v-if="lead.next_followup_at" :class="fuBadgeClass" class="font-bold px-1.5 py-0.5 rounded">
              {{ fuLabel }} • {{ formatDateTime(lead.next_followup_at) }}
            </span>
          </div>
        </div>
      </div>

      <button
        type="button"
        @click="$emit('delete', lead)"
        class="p-1.5 rounded-lg theme-text-muted hover:text-red-500 hover:theme-bg-sec transition-colors shrink-0"
        title="Hapus lead"
      >
        <Trash2 class="w-4 h-4" />
      </button>
    </div>

    <div v-if="lead.pain_point || lead.next_action" class="space-y-1.5 text-xs theme-bg-sec p-2.5 rounded-lg border theme-border">
      <div v-if="lead.pain_point"><span class="font-bold theme-text-muted">Pain:</span> {{ lead.pain_point }}</div>
      <div v-if="lead.next_action"><span class="font-bold theme-text-muted">Next:</span> {{ lead.next_action }}</div>
    </div>

    <input
      v-model="lead.notes"
      @blur="$emit('save-notes', lead)"
      @keyup.enter="($event.target as HTMLInputElement).blur()"
      type="text"
      placeholder="Tulis catatan singkat..."
      class="w-full text-xs theme-bg-sec border theme-border rounded-lg px-3 py-2 focus:outline-none focus:border-[var(--accent)]"
    />

    <div class="flex items-center gap-1.5 flex-wrap">
      <button
        type="button"
        @click="$emit('update-field', lead, 'comm_status', 'Replied')"
        class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition"
        :class="lead.comm_status === 'Replied'
          ? 'bg-emerald-500 text-white border-emerald-500'
          : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20'"
      >
        ✓ Replied
      </button>
      <button
        type="button"
        @click="$emit('update-field', lead, 'comm_status', 'No Response')"
        class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition"
        :class="lead.comm_status === 'No Response'
          ? 'bg-amber-500 text-white border-amber-500'
          : 'border-amber-500/30 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20'"
      >
        No Response
      </button>
      <button
        type="button"
        @click="$emit('quick-fu', lead, 3)"
        class="px-2.5 py-1 rounded-lg text-[11px] font-bold border theme-border theme-bg-sec theme-text-muted hover:theme-text transition"
      >
        +FU 3h
      </button>
    </div>

    <div class="grid grid-cols-2 gap-2">
      <div>
        <label class="block text-[10px] uppercase font-bold theme-text-muted mb-1">Komunikasi</label>
        <select
          :value="lead.comm_status"
          @change="$emit('update-field', lead, 'comm_status', ($event.target as HTMLSelectElement).value)"
          class="input w-full text-xs font-bold py-2"
        >
          <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
        </select>
      </div>
      <div>
        <label class="block text-[10px] uppercase font-bold theme-text-muted mb-1">Konversi</label>
        <select
          :value="lead.conversion_status"
          @change="$emit('update-field', lead, 'conversion_status', ($event.target as HTMLSelectElement).value)"
          class="input w-full text-xs font-bold py-2"
        >
          <option v-for="cv in CONV_STATUS_OPTIONS" :key="cv" :value="cv">{{ cv }}</option>
        </select>
      </div>
    </div>

    <div class="space-y-2 pt-2 border-t theme-border">
      <button
        type="button"
        @click="$emit('outreach', lead)"
        :disabled="outreaching"
        class="btn btn-primary btn-sm w-full flex items-center justify-center gap-1.5 py-2.5 font-bold"
      >
        <Zap class="w-3.5 h-3.5" />
        <span>{{ outreaching ? 'Memproses...' : `1-Tap Outreach (${platformCfg.label})` }}</span>
      </button>

      <div class="grid grid-cols-2 gap-2">
        <button
          type="button"
          @click="$emit('open-history', lead)"
          class="btn btn-secondary btn-sm flex items-center justify-center gap-1.5 py-2"
        >
          <History class="w-3.5 h-3.5" />
          <span>Riwayat ({{ interactionCount }})</span>
        </button>

        <button
          type="button"
          @click="$emit('open-edit', lead)"
          class="btn btn-secondary btn-sm flex items-center justify-center gap-1.5 py-2"
        >
          <Edit3 class="w-3.5 h-3.5" />
          <span>Edit & Jadwal FU</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { ExternalLink, Trash2, Zap, History, Edit3 } from 'lucide-vue-next'
import {
  type CrmLead,
  type IxieraAccountMatch,
  COMM_STATUS_OPTIONS,
  CONV_STATUS_OPTIONS,
  getLeadPlatformConfig,
  getQuotaLimit,
  formatIxieraPlan,
  getSuggestedConversion,
  getFollowUpCategory,
  formatRelativeTime,
  formatDateTime,
} from './crmPlatforms'

const props = defineProps<{
  lead: CrmLead
  selected: boolean
  ixieraUser: IxieraAccountMatch | null
  interactionCount: number
  outreaching: boolean
}>()

defineEmits<{
  (e: 'toggle-select', id: string): void
  (e: 'delete', lead: CrmLead): void
  (e: 'save-notes', lead: CrmLead): void
  (e: 'update-field', lead: CrmLead, field: 'comm_status' | 'conversion_status', value: string): void
  (e: 'quick-fu', lead: CrmLead, days: number): void
  (e: 'outreach', lead: CrmLead): void
  (e: 'open-history', lead: CrmLead): void
  (e: 'open-edit', lead: CrmLead): void
}>()

const platformCfg = computed(() => getLeadPlatformConfig(props.lead))
const suggestedConv = computed(() => (props.ixieraUser ? getSuggestedConversion(props.lead, props.ixieraUser) : null))

const interestClass = computed(() => {
  if (props.lead.interest_level === 'High') return 'bg-emerald-500/15 text-emerald-500'
  if (props.lead.interest_level === 'Low') return 'bg-red-500/10 text-red-400'
  return 'bg-amber-500/15 text-amber-500'
})

const ixieraBadgeClass = computed(() => {
  if (!props.ixieraUser) return ''
  if (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(props.ixieraUser.plan)) {
    return 'bg-emerald-500/15 text-emerald-500 border-emerald-500/30'
  }
  if (props.ixieraUser.plan === 'trial') return 'bg-blue-500/15 text-blue-400 border-blue-500/30'
  return 'theme-bg-sec theme-text-muted theme-border'
})

const fuCategory = computed(() => getFollowUpCategory(props.lead))
const fuLabel = computed(() => (fuCategory.value === 'OVERDUE' ? 'OVERDUE' : fuCategory.value === 'TODAY' ? 'HARI INI' : 'UPCOMING'))
const fuBadgeClass = computed(() =>
  fuCategory.value === 'OVERDUE'
    ? 'bg-red-500/15 text-red-500'
    : fuCategory.value === 'TODAY'
    ? 'bg-amber-500/15 text-amber-500'
    : 'bg-blue-500/15 text-blue-500'
)
</script>

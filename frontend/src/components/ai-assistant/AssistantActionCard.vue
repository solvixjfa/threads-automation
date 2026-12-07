<template>
  <div v-if="action && action.type" class="mt-2.5 p-3 rounded-lg border theme-border theme-bg space-y-2.5">
    <div class="flex items-center justify-between gap-2">
      <span class="text-[11px] font-mono font-semibold uppercase tracking-wider theme-text-muted">
        Aksi: {{ actionLabel }}
      </span>
      <span
        class="text-[10px] font-mono px-2 py-0.5 rounded border theme-border uppercase"
      >
        {{ status }}
      </span>
    </div>

    <div class="text-xs space-y-1 theme-text-muted">
      <p v-if="action.type === 'schedule_single'" class="theme-text whitespace-pre-wrap">
        "{{ action.payload?.text }}" · +{{ action.payload?.delay_minutes || 30 }} menit
      </p>
      <p v-else-if="action.type === 'bulk_schedule'" class="theme-text">
        Topik: <b>{{ action.payload?.topic }}</b> · {{ action.payload?.count || 10 }} post ({{ action.payload?.schedule_mode || 'daily_15' }})
      </p>
      <p v-else-if="action.type === 'reschedule_post'" class="theme-text font-mono text-[11px]">
        Post ID: {{ action.payload?.post_id }} · Geser {{ action.payload?.shift_minutes || 60 }} menit
      </p>
      <p v-else-if="action.type === 'delete_post'" class="theme-text font-mono text-[11px]">
        Hapus Post ID: {{ action.payload?.post_id }}
      </p>
      <p v-else-if="action.type === 'toggle_autopilot'" class="theme-text">
        Set Autopilot menjadi: <b>{{ action.payload?.is_active ? 'AKTIF' : 'NONAKTIF' }}</b>
      </p>
    </div>

    <div v-if="status === 'pending'" class="flex items-center gap-2 pt-1">
      <button
        type="button"
        :disabled="busy"
        @click="$emit('confirm', action)"
        class="px-3 py-1.5 rounded-md bg-zinc-950 text-white dark:bg-white dark:text-zinc-950 text-xs font-semibold hover:opacity-90 disabled:opacity-40 transition"
      >
        {{ busy ? 'Mengeksekusi...' : 'Jalankan Aksi' }}
      </button>
      <button
        type="button"
        :disabled="busy"
        @click="$emit('cancel')"
        class="px-3 py-1.5 rounded-md border theme-border text-xs font-medium hover:bg-zinc-500/10 disabled:opacity-40 transition"
      >
        Batal
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  action: { type: string; label?: string; payload?: Record<string, any> } | null
  status: string
  busy?: boolean
}>()

defineEmits<{
  (e: 'confirm', action: any): void
  (e: 'cancel'): void
}>()

const ACTION_LABELS: Record<string, string> = {
  schedule_single: 'Jadwalkan 1 Post',
  bulk_schedule: 'Bulk Generate & Jadwal',
  reschedule_post: 'Geser Jam Antrean',
  delete_post: 'Hapus Antrean',
  toggle_autopilot: 'Ubah Status Autopilot',
}

const actionLabel = computed(() => {
  if (!props.action) return ''
  return props.action.label || ACTION_LABELS[props.action.type] || props.action.type
})
</script>

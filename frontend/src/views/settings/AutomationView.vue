<template>
  <div class="space-y-6 pb-24">
    <div class="flex items-start justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">{{ $t('settings.tabs.automation') }}</h2>
        <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_automation') }}</p>
      </div>
      <RouterLink
        to="/content/bulk"
        class="px-3 py-1.5 rounded-lg border theme-border text-xs font-semibold hover:bg-zinc-500/10 shrink-0"
      >
        Buka Bulk AI →
      </RouterLink>
    </div>

    <div class="card p-4 space-y-3">
      <div class="text-sm font-bold">Autopilot & Bot</div>
      <AutopilotBotPanel />
    </div>
  </div>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
import AutopilotBotPanel from '../../components/AutopilotBotPanel.vue'
</script>

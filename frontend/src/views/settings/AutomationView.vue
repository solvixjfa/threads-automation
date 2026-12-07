<template>
  <div class="space-y-6">
    <div>
      <h2 class="text-lg font-bold">{{ $t('settings.tabs.automation') }}</h2>
      <p class="text-xs theme-text-muted mt-0.5">{{ $t('profile.desc_automation') }}</p>
    </div>

    <div class="card p-4 space-y-3">
      <div class="text-sm font-bold">Bulk Generate (5 - 100 Post)</div>
      <BulkGeneratePanel />
    </div>

    <div class="card p-4 space-y-3">
      <div class="text-sm font-bold">Autopilot & Bot</div>
      <AutopilotBotPanel />
    </div>
  </div>
</template>

<script setup lang="ts">
import BulkGeneratePanel from '../../components/BulkGeneratePanel.vue'
import AutopilotBotPanel from '../../components/AutopilotBotPanel.vue'
</script>

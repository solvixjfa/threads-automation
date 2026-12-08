<template>
  <div class="space-y-4 pb-24">
    <div>
      <h2 class="text-lg font-bold">Bulk AI Generate</h2>
      <p class="text-xs theme-text-muted mt-0.5">
        Generate 5–100 postingan sekaligus (Single atau Utasan Stack berantai) dan jadwalkan otomatis ke antrean.
      </p>
    </div>

    <div class="card p-4">
      <BulkGeneratePanel />
    </div>
  </div>
</template>

<script setup lang="ts">
import BulkGeneratePanel from '../../components/BulkGeneratePanel.vue'
</script>

<template>
  <div :class="['card', { 'card-hover': hover, 'p-5': padding }]">
    <div v-if="$slots.header" class="mb-4 pb-3 divider"><slot name="header" /></div>
    <slot />
    <div v-if="$slots.footer" class="mt-4 pt-4 border-t theme-border"><slot name="footer" /></div>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{ hover?: boolean; padding?: boolean }>(), { hover: false, padding: true })
</script>

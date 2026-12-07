<template>
  <button
    type="button"
    @click="$emit('open')"
    class="group fixed bottom-20 left-4 md:bottom-6 md:left-6 z-40 inline-flex items-center gap-2 pl-3 pr-3.5 py-2.5 rounded-full border border-zinc-800 dark:border-zinc-200 bg-zinc-950 text-white dark:bg-zinc-50 dark:text-zinc-950 shadow-[0_8px_28px_rgb(0,0,0,0.22)] hover:-translate-y-0.5 active:translate-y-0 transition-all duration-200"
    aria-label="Buka Asisten AI"
  >
    <span class="relative flex items-center justify-center w-5 h-5 rounded-full bg-white/10 dark:bg-black/10">
      <svg
        class="w-3.5 h-3.5 transition-transform duration-300 group-hover:scale-110"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
        <path d="M8 10h8M8 14h5" />
      </svg>
      <span
        v-if="hasPendingAction"
        class="absolute -top-0.5 -right-0.5 flex h-2 w-2"
      >
        <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-white dark:bg-zinc-950 opacity-75"></span>
        <span class="relative inline-flex rounded-full h-2 w-2 bg-white dark:bg-zinc-950"></span>
      </span>
    </span>
    <span class="text-xs font-semibold tracking-tight">AI Chat</span>
  </button>
</template>

<script setup lang="ts">
defineProps<{
  hasPendingAction?: boolean
}>()
defineEmits<{
  (e: 'open'): void
}>()
</script>

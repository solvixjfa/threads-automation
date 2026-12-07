<template>
  <div class="space-y-1 relative" ref="dropdownRef" @keydown.esc="isOpen = false">
    <label v-if="label" class="label">{{ label }}</label>

    <button
      type="button"
      @click="toggle"
      :disabled="disabled"
      class="input w-full flex items-center justify-between gap-2 text-left"
      :class="{ 'opacity-50 cursor-not-allowed': disabled, 'border-[var(--text-primary)]': isOpen }"
    >
      <span class="truncate" :class="!selectedLabel ? 'theme-text-muted' : 'theme-text'">
        {{ selectedLabel || placeholder || 'Select...' }}
      </span>
      <svg class="w-4 h-4 shrink-0 transition-transform duration-150 theme-text-muted" :class="{ 'rotate-180': isOpen }" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
      </svg>
    </button>

    <div
      v-if="isOpen"
      :class="placement === 'top' ? 'bottom-full mb-1.5' : 'mt-1.5'"
      class="absolute z-[100] w-full rounded-xl overflow-hidden border theme-bg-elevated"
      style="border-color: var(--border-strong); box-shadow: var(--shadow-elevated);"
    >
      <ul class="max-h-60 overflow-y-auto py-1 divide-y divide-transparent">
        <li
          v-for="opt in options"
          :key="opt.value"
          @click="select(opt.value)"
          class="px-3 py-2 text-sm cursor-pointer flex items-center justify-between gap-2 transition-colors"
          :class="modelValue === opt.value ? 'font-semibold theme-text theme-bg-hover' : 'theme-text-sec hover:theme-bg-hover hover:theme-text'"
        >
          <span class="truncate">{{ opt.label }}</span>
          <svg v-if="modelValue === opt.value" class="w-3.5 h-3.5 shrink-0 theme-text" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
          </svg>
        </li>
        <li v-if="options.length === 0" class="px-3 py-3 text-xs theme-text-muted text-center">
          No options available
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

const props = defineProps<{
  modelValue: string
  options: { label: string; value: string }[]
  label?: string
  placeholder?: string
  disabled?: boolean
  placement?: 'bottom' | 'top'
}>()

const emit = defineEmits(['update:modelValue'])
const isOpen = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

const selectedLabel = computed(() => {
  const opt = props.options.find(o => o.value === props.modelValue)
  return opt ? opt.label : ''
})

function toggle() {
  if (!props.disabled) isOpen.value = !isOpen.value
}

function select(val: string) {
  emit('update:modelValue', val)
  isOpen.value = false
}

function handleClickOutside(e: MouseEvent) {
  if (dropdownRef.value && !dropdownRef.value.contains(e.target as Node)) {
    isOpen.value = false
  }
}

onMounted(() => document.addEventListener('click', handleClickOutside))
onUnmounted(() => document.removeEventListener('click', handleClickOutside))
</script>

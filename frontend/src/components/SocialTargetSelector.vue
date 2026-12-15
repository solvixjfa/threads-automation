<template>
  <div v-if="socialStore.instagramAccounts.length > 0" class="pt-3 border-t theme-border">
    <Select
      :modelValue="modelValue"
      @update:modelValue="$emit('update:modelValue', $event)"
      :options="targetOptions"
      :label="$i18n.locale === 'id' ? 'Target Publikasi Platform' : 'Target Publishing Platform'"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import Select from './ui/Select.vue'
import { useSocialAccountStore } from '../stores/socialAccounts'

defineProps<{
  modelValue: string
}>()

defineEmits(['update:modelValue'])

const { locale } = useI18n()
const socialStore = useSocialAccountStore()

const targetOptions = computed(() => {
  const isId = locale.value === 'id'
  const opts = [
    {
      value: 'threads_only',
      label: isId ? 'Threads Saja' : 'Threads Only',
    },
  ]

  for (const ig of socialStore.instagramAccounts) {
    const uname = ig.username ? `@${ig.username}` : 'Instagram'
    opts.push({
      value: `both:${ig.id}`,
      label: isId ? `Threads + Instagram (${uname})` : `Threads + Instagram (${uname})`,
    })
    opts.push({
      value: `ig:${ig.id}`,
      label: isId ? `Instagram Saja (${uname})` : `Instagram Only (${uname})`,
    })
  }

  return opts
})

onMounted(() => {
  if (!socialStore.initialized) {
    socialStore.fetchSocialAccounts()
  }
})
</script>

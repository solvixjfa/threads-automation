<template>
  <div class="space-y-8 relative">
    <div>
      <h1 class="text-2xl font-bold tracking-tight">{{ $t('content.composer.title') }}</h1>
      <p class="text-sm theme-text-muted mt-1">{{ $t('content.composer.subtitle') }}</p>
    </div>

    <Card>
      <template #header>
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full animate-pulse" style="background: var(--accent);"></span>
            <h2 class="text-xs font-bold uppercase tracking-wide">{{ $t('content.composer.ai_planner') }}</h2>
          </div>
          <button @click="showAiPanel = !showAiPanel" class="text-xs font-bold theme-text hover:underline">
            {{ showAiPanel ? $t('content.composer.hide_panel') : $t('content.composer.auto_generate') }}
          </button>
        </div>
      </template>

      <div v-if="showAiPanel" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <Input v-model="aiTopic" :label="$t('content.composer.topic')" :placeholder="$t('content.composer.topic_ph')" />
          <Select 
            v-model="aiTone" 
            :label="$t('content.composer.tone')" 
            :options="toneOptions" 
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 p-3 rounded-lg border theme-border" style="background: var(--bg-sec);">
          <Select 
            v-model="aiProvider" 
            :label="$t('content.composer.provider')" 
            :options="[{label: 'Groq (Fast)', value: 'groq'}, {label: 'Gemini (Smart)', value: 'gemini'}]" 
            @update:model-value="handleProviderChange"
          />
          <Select 
            v-model="aiModel" 
            :label="$t('content.composer.model')" 
            :options="availableModels"
            :disabled="isLoadingModels || availableModels.length === 0"
            :placeholder="isLoadingModels ? 'Loading...' : 'Select a model'"
          />
        </div>
          <div v-if="availableKnowledge.length > 0" class="mb-4 relative">
            <label class="text-sm font-medium mb-1 block">Pilih Knowledge (Opsional)</label>
            <!-- Trigger Dropdown -->
            <div @click="isKnowledgeDropdownOpen = !isKnowledgeDropdownOpen" class="input w-full cursor-pointer flex justify-between items-center text-sm">
              <span class="truncate" :class="selectedKnowledgeIds.length === 0 ? 'opacity-50' : ''">
                {{ selectedKnowledgeIds.length > 0 ? selectedKnowledgeIds.length + ' Knowledge dipilih' : 'Kosongkan untuk auto RAG' }}
              </span>
              <svg class="w-4 h-4 transition-transform" :class="{'rotate-180': isKnowledgeDropdownOpen}" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
            </div>
            <!-- Menu Dropdown Melayang -->
            <div v-if="isKnowledgeDropdownOpen" class="absolute z-50 w-full mt-1 bg-[#1a1a1a] border border-gray-700 rounded-lg shadow-xl max-h-48 overflow-y-auto">
              <label v-for="k in availableKnowledge" :key="k.id" class="flex items-center gap-3 px-4 py-3 hover:bg-gray-800 cursor-pointer border-b border-gray-800 last:border-0">
                <input type="checkbox" :value="k.id" v-model="selectedKnowledgeIds" class="w-4 h-4 rounded border-gray-600 bg-gray-700 text-blue-600 focus:ring-blue-500" />
                <!-- PASTI KAN YANG DIAMBIL ADALAH k.title (DOCUMENT TITLE) -->
                <span class="text-sm text-gray-200 truncate">{{ k.title }}</span>
              </label>
            </div>
          </div>
          <div v-if="availableKnowledge.length > 0" class="mb-4">
            <label class="text-sm font-medium mb-1 block">Pilih Knowledge (Opsional)</label>
            
            <p class="text-[10px] opacity-60 mt-1">Pilih satu atau lebih. Kosongkan untuk pakai auto RAG.</p>
          </div>

        <div v-if="aiTone === 'Custom Prompt'">
          <Textarea v-model="customPrompt" :label="$t('content.composer.custom_instruction')" :rows="3" :placeholder="$t('content.composer.custom_ph')" />
        </div>

        <div class="flex justify-end items-center gap-4 mt-2">
          <div class="flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-bold transition-colors"
            :style="isUsingOwnKey ? 'border-color: var(--success); color: var(--success);' : (aiCredits > 0 ? 'border-color: var(--accent); color: var(--accent);' : 'border-color: var(--danger); color: var(--danger);')">
            <span class="w-2 h-2 rounded-full" :style="isUsingOwnKey ? 'background: var(--success);' : (aiCredits > 0 ? 'background: var(--accent);' : 'background: var(--danger);')"></span>
            <span v-if="isUsingOwnKey">Unlimited (Own Key)</span>
            <span v-else-if="aiCredits > 0">{{ aiCredits.toLocaleString('id-ID') }} Tokens</span>
            <span v-else>Out of Tokens</span>
          </div>

          
          
          <Button @click="generateAiIdeas" :disabled="isGenerating || !aiTopic || (aiTone === 'Custom Prompt' && !customPrompt) || (!isUsingOwnKey && aiCredits <= 0) || !aiModel" :loading="isGenerating">
            {{ isGenerating ? $t('content.composer.generating') : $t('content.composer.generate_plan') }}
          </Button>
        </div>

        <div v-if="aiResults.length > 0" class="pt-3 divider">
          <div class="card p-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">
                {{ $t('content.composer.draft_of', { n: currentAiIndex + 1, total: aiResults.length }) }}
              </span>
              <button @click="closeAiResults" type="button" class="p-1.5 rounded-md hover:theme-bg-hover transition" :aria-label="$t('content.composer.close')">
                <X class="w-4 h-4" />
              </button>
            </div>

            <div class="flex items-center justify-center gap-2">
              <button v-for="(item, idx) in aiResults" :key="'dot-' + idx"
                @click="currentAiIndex = idx"
                type="button"
                class="w-7 h-7 rounded-full text-xs font-bold transition"
                :class="currentAiIndex === idx ? 'bg-[var(--text)] text-[var(--bg)]' : 'theme-bg-sec theme-text-muted border theme-border hover:theme-text'">
                {{ idx + 1 }}
              </button>
            </div>

            <div class="space-y-2 min-w-0">
              <div class="inline-block px-2.5 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider bg-[var(--accent)] text-[var(--accent-text)] leading-tight break-words whitespace-normal">
                {{ aiResults[currentAiIndex].title }}
              </div>
              <p class="text-xs whitespace-pre-wrap leading-relaxed break-words theme-text">{{ aiResults[currentAiIndex].content }}</p>
            </div>

            <div class="flex items-center justify-between gap-2 pt-1">
              <Button variant="secondary" size="sm" @click="prevAi" :disabled="currentAiIndex === 0">
                {{ $t('content.composer.prev') }}
              </Button>
              <Button size="sm" @click="applyCurrentAi">
                {{ $t('content.composer.use_draft') }}
              </Button>
              <Button variant="secondary" size="sm" @click="nextAi" :disabled="currentAiIndex >= aiResults.length - 1">
                {{ $t('content.composer.next') }}
              </Button>
            </div>
          </div>
        </div>
      </div>
    </Card>

    <Card>
      <div class="flex justify-between items-center mb-4">
        <span class="text-xs font-bold uppercase tracking-wide">{{ $t('content.composer.main_text') }}</span>
        <div class="flex items-center gap-2">
          <Badge v-if="postText.length > 500" variant="accent">Auto-Split ({{ threadParts.length }})</Badge>
          <span class="text-xs font-medium" :class="postText.length > 500 ? 'theme-text font-bold' : 'theme-text-muted'">{{ postText.length }} {{ $t('content.composer.chars') }}</span>
        </div>
      </div>

      <div v-if="mediaUrl && threadParts.length > 1" class="flex items-center gap-2 mb-3">
        <span class="text-[11px] font-bold theme-text-muted">Lampirkan ke:</span>
        <select v-model="targetImagePart" class="input text-xs py-1 px-2" style="width: auto;">
          <option v-for="(part, idx) in threadParts" :key="idx" :value="idx">
            Part {{ idx + 1 }}
          </option>
        </select>
      </div>

      <div v-if="selectedFiles.length > 1" class="mb-3 space-y-1.5">
        <div class="flex items-center justify-between text-xs font-semibold theme-text-muted">
          <span>Carousel / Multi-Slide ({{ selectedFiles.length }} media)</span>
          <button @click="clearAllMedia" type="button" class="underline hover:opacity-80">Hapus Semua</button>
        </div>
        <div class="flex gap-2 overflow-x-auto pb-1">
          <div v-for="(item, idx) in mediaPreviews" :key="idx" class="relative w-24 h-28 shrink-0 rounded-lg overflow-hidden border theme-border">
            <img :src="item.url" class="w-full h-full object-cover" />
            <span class="absolute bottom-1 left-1 px-1.5 py-0.5 text-[10px] font-bold rounded bg-black/75 text-white">{{ idx + 1 }}</span>
            <button @click="removeMediaAt(idx)" type="button" class="absolute top-1 right-1 p-1 rounded-full bg-black/70 text-white hover:bg-black">
              <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
            </button>
          </div>
        </div>
      </div>
      <div v-else-if="mediaUrl" class="relative w-full max-w-sm mb-3 rounded-lg overflow-hidden border theme-border">
        <video v-if="selectedFile?.type?.startsWith('video/')" :src="mediaUrl" controls class="w-full h-auto object-cover" />
        <img v-else :src="mediaUrl" class="w-full h-auto object-cover" />
        <button @click="clearAllMedia" type="button" class="absolute top-2 right-2 p-1.5 rounded-full bg-black/60 text-white hover:bg-black transition">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
        </button>
      </div>

      <div class="flex items-center gap-2 mb-2">
        <input type="file" accept="image/jpeg,image/png,image/webp,video/mp4,video/quicktime" multiple ref="fileInput" @change="handleFileUpload" class="hidden" />
        <Button variant="secondary" size="sm" type="button" @click="fileInput?.click()" :loading="isUploading">
          <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
          {{ isUploading ? 'Uploading...' : 'Tambah Gambar' }}
        </Button>
        <Button variant="secondary" size="sm" type="button" @click="openVisualStudio">
          <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path></svg>
          Visual Studio
        </Button>
      </div>

      <Textarea v-model="postText" :rows="6" :placeholder="$t('content.composer.draft_ph')" />

      <!-- LOCATION TAGGING -->
      <div class="mt-3 p-3 rounded-xl border theme-border theme-bg-sec space-y-2">
        <div class="flex items-center justify-between gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wide theme-text-muted flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>
            Tag Lokasi (Opsional)
          </span>
          <button
            v-if="selectedLocation"
            type="button"
            @click="clearSelectedLocation"
            class="text-[11px] font-bold theme-text-muted hover:theme-text"
          >
            Hapus Lokasi
          </button>
        </div>

        <div v-if="selectedLocation" class="flex items-center justify-between gap-2 px-3 py-2 rounded-lg border theme-border" style="background: var(--bg);">
          <div class="min-w-0">
            <p class="text-xs font-bold theme-text truncate">{{ selectedLocation.name }}</p>
            <p v-if="selectedLocation.city || selectedLocation.country" class="text-[11px] theme-text-muted truncate">
              {{ [selectedLocation.city, selectedLocation.country].filter(Boolean).join(', ') }}
            </p>
          </div>
          <span class="badge badge-accent text-[10px] shrink-0">Terpilih</span>
        </div>

        <div v-else class="space-y-2">
          <div class="flex gap-2">
            <input
              v-model="locationQuery"
              @input="onLocationInput"
              @keyup.enter="searchLocations"
              type="text"
              placeholder="Ketik nama tempat atau kota..."
              class="input text-xs flex-1 min-w-0"
            />
            <Button size="sm" variant="secondary" type="button" @click="searchLocations(false)" :loading="isSearchingLocation">
              Cari
            </Button>
          </div>

          <div v-if="locationResults.length > 0" class="max-h-40 overflow-y-auto rounded-lg border theme-border divide-y" style="background: var(--bg);">
            <button
              v-for="loc in locationResults"
              :key="loc.id"
              type="button"
              @click="selectLocation(loc)"
              class="w-full text-left px-3 py-2 hover:opacity-80 transition flex items-center justify-between gap-2"
            >
              <div class="min-w-0">
                <p class="text-xs font-bold theme-text truncate">{{ loc.name }}</p>
                <p v-if="loc.address || loc.city || loc.country" class="text-[11px] theme-text-muted truncate">
                  {{ [loc.address, loc.city, loc.country].filter(Boolean).join(', ') }}
                </p>
              </div>
              <span class="text-[10px] font-bold theme-text-muted shrink-0">Pilih</span>
            </button>
          </div>
        </div>
      </div>

      <div
        @click="shareToInstagram = !shareToInstagram"
        role="switch"
        :aria-checked="shareToInstagram"
        tabindex="0"
        @keydown.space.prevent="shareToInstagram = !shareToInstagram"
        class="mt-4 flex items-center justify-between gap-3 p-3.5 rounded-xl border theme-border theme-bg-sec cursor-pointer select-none transition hover:opacity-95"
      >
        <div class="flex items-center gap-3 min-w-0">
          <div class="w-9 h-9 rounded-lg border theme-border flex items-center justify-center shrink-0" style="background: var(--bg);">
            <svg class="w-4 h-4 theme-text" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect>
              <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path>
              <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line>
            </svg>
          </div>
          <div class="min-w-0">
            <p class="text-xs font-bold theme-text truncate">{{ $t('content.composer.share_ig_title') }}</p>
            <p class="text-[11px] theme-text-muted truncate">{{ $t('content.composer.share_ig_desc') }}</p>
          </div>
        </div>
        <button
          type="button"
          @click.stop="shareToInstagram = !shareToInstagram"
          class="relative w-11 h-6 rounded-full transition-colors shrink-0 border theme-border"
          :style="shareToInstagram ? 'background: var(--accent);' : 'background: var(--bg);'"
          :aria-label="$t('content.composer.share_ig_title')"
        >
          <span
            class="absolute top-0.5 left-0.5 w-4 h-4 rounded-full transition-transform"
            :class="shareToInstagram ? 'translate-x-5' : 'translate-x-0'"
            :style="shareToInstagram ? 'background: var(--accent-text);' : 'background: var(--text-muted, #888);'"
          ></span>
        </button>
      </div>

      <div v-if="threadParts.length > 1" class="space-y-3 pt-3 divider mt-4">
        <span class="text-xs font-bold uppercase tracking-wide">{{ $t('content.composer.split_preview') }} ({{ threadParts.length }})</span>
        <div v-for="(part, idx) in threadParts" :key="idx" class="p-3 rounded-xl theme-bg-sec border theme-border space-y-1.5">
          <div class="flex justify-between items-center text-[11px] font-bold theme-text-muted">
            <span>Part {{ idx + 1 }} / {{ threadParts.length }}</span>
            <span :class="part.length > 500 ? 'font-bold' : ''" :style="part.length > 500 ? 'color: var(--danger);' : ''">{{ part.length }} / 500</span>
          </div>
          <textarea v-model="threadParts[idx]" rows="3" class="textarea text-xs"></textarea>
        </div>
      </div>

      <SocialTargetSelector v-model="publishTarget" class="mt-4" />

      <div class="flex flex-wrap items-center gap-3 mt-4">
        <Button variant="secondary" @click="checkScore" :disabled="isChecking || !postText">
          {{ isChecking ? $t('content.composer.checking') : $t('content.composer.check_score') }}
        </Button>                                                  
        <div class="flex-1 flex justify-end items-center gap-3 flex-wrap">
          <BestTimeChip @apply="(val) => scheduledDate = val" />
          <input v-model="scheduledDate" type="datetime-local" class="input" style="width: auto;" />
          <Button @click="schedulePost" :disabled="isSaving" :loading="isSaving">
            {{ isSaving ? $t('content.composer.saving') : (threadParts.length > 1 ? $t('content.composer.schedule_threads', { n: threadParts.length }) : $t('content.composer.schedule')) }}
          </Button>
        </div>
      </div>
    </Card>                                                        
    
    <Teleport to="body">                                                 
      <div v-if="scoreResult" class="fixed inset-0 backdrop-blur-sm z-[100] flex items-center justify-center p-4" style="background: rgba(0,0,0,0.6);">                                                          
        <div class="card max-w-md w-full p-6 space-y-4 shadow-2xl" style="background: var(--bg);">
          <div class="flex justify-between items-center pb-3 divider">
            <h3 class="text-sm font-bold uppercase tracking-wide theme-text">{{ $t('content.composer.modal_title') }}</h3>
            <Badge :variant="scoreResult.score >= 80 ? 'accent' : (scoreResult.score >= 60 ? 'default' : 'danger')">
              {{ scoreResult.score }} / 100
            </Badge>
          </div>
          
          <div class="space-y-2">
            <label class="label theme-text-muted">{{ scoreResult.isAi ? 'Deep AI Feedback' : 'Quick Feedback' }}</label>
            <ul class="text-xs leading-relaxed theme-bg-sec p-3.5 rounded-xl border theme-border space-y-1.5 list-disc pl-6 theme-text">
              <li v-for="(fb, i) in scoreResult.feedback" :key="i">{{ fb }}</li>
            </ul>
          </div>

          <div v-if="!scoreResult.isAi" class="pt-2 border-t theme-border flex justify-between items-center">
            <span class="text-[10px] theme-text-muted">Want deeper analysis?</span>
            <Button 
              @click="deepAiScore" 
              :disabled="isDeepScoring || (!isUsingOwnKey && aiCredits <= 0)" 
              :loading="isDeepScoring"
              size="sm"
            >
              {{ isDeepScoring ? $t('content.composer.modal_deep_ai_loading') : $t('content.composer.modal_deep_ai') }}
            </Button>
          </div>

          <div class="flex justify-end pt-2">
            <Button variant="secondary" @click="scoreResult = null">{{ $t('content.composer.modal_close') }}</Button>
          </div>                                                           
        </div>
      </div>                                                           
    </Teleport>
  </div>
  <!-- LengthTarget Banner -->
  <Teleport to="body">
    <div v-if="targetLength" style="position: fixed; bottom: 1.5rem; left: 50%; transform: translateX(-50%); z-index: 9999; background: #0f0f0f; border: 1px solid #262626; border-radius: 10px; padding: 10px 14px; display: flex; align-items: center; gap: 10px; box-shadow: 0 8px 32px rgba(0,0,0,0.6); color: #e5e5e5; max-width: calc(100vw - 2rem); min-width: 220px;">
      <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0; opacity: 0.6;"><line x1="21" x2="3" y1="6" y2="6"/><line x1="15" x2="3" y1="12" y2="12"/><line x1="17" x2="3" y1="18" y2="18"/></svg>
      <div style="flex: 1; min-width: 0;">
        <div style="font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; opacity: 0.5; margin-bottom: 2px;">Target panjang</div>
        <div style="font-size: 13px; font-weight: 600;">{{ targetLength }} karakter</div>
      </div>
      <button @click="targetLength = ''" style="background: transparent; border: none; color: #8a8a8a; cursor: pointer; padding: 6px; display: flex; align-items: center; border-radius: 6px;">
        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" x2="6" y1="6" y2="18"/><line x1="6" x2="18" y1="6" y2="18"/></svg>
      </button>
    </div>
  </Teleport>
</template>

<script setup lang="ts">                                           
import { ref, watch, onMounted, onUnmounted, computed } from 'vue'
import { X } from 'lucide-vue-next'
import { supabase } from '../lib/supabase'                         
import { useNotify } from '../composables/useNotify'
import { useI18n } from 'vue-i18n'
import BestTimeChip from '../components/BestTimeChip.vue'
import SocialTargetSelector from '../components/SocialTargetSelector.vue'
import { useSocialPublish } from '../composables/useSocialPublish'
import { Card, Button, Input, Textarea, Badge, Select } from '../components/ui'
import { useRouter } from 'vue-router'
import { useAccountStore } from '../stores/accounts'
import { useComposerStore } from '../stores/composer'

const accountStore = useAccountStore()
const composerStore = useComposerStore()
const router = useRouter()
                                                                  
const { showToast } = useNotify()
const { t } = useI18n()
                                                                  
const postText = ref('')
const mediaUrl = ref('')
const targetImagePart = ref(0)
const selectedFile = ref<File | null>(null)
const selectedFiles = ref<File[]>([])
const mediaPreviews = computed(() =>
  selectedFiles.value.map((f) => ({
    url: URL.createObjectURL(f),
    type: f.type.startsWith('video/') ? ('VIDEO' as const) : ('IMAGE' as const),
  }))
)
function clearAllMedia() {
  mediaUrl.value = ''
  selectedFile.value = null
  selectedFiles.value = []
  if (fileInput.value) fileInput.value.value = ''
}
function removeMediaAt(idx: number) {
  selectedFiles.value.splice(idx, 1)
  selectedFile.value = selectedFiles.value[0] || null
  mediaUrl.value = selectedFile.value ? URL.createObjectURL(selectedFile.value) : ''
}
const isUploading = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)
const threadParts = ref<string[]>([])
const scheduledDate = ref('')
const shareToInstagram = ref(false)
const publishTarget = ref('threads_only')
const { scheduleSocialPost } = useSocialPublish()
const locationQuery = ref('')
const locationResults = ref<any[]>([])
const selectedLocation = ref<any | null>(null)
const isSearchingLocation = ref(false)

async function ensureComposerAccountId() {
  if (currentAccountId.value) return currentAccountId.value
  const account = await accountStore.ensureActiveAccount()
  if (!account) throw new Error('Threads account not connected')
  currentAccountId.value = account.id
  return account.id
}

let locationDebounceTimer: ReturnType<typeof setTimeout> | null = null

function onLocationInput() {
  if (locationDebounceTimer) clearTimeout(locationDebounceTimer)
  const q = locationQuery.value.trim()
  if (q.length < 2) {
    locationResults.value = []
    return
  }
  locationDebounceTimer = setTimeout(() => {
    searchLocations(true)
  }, 450)
}

async function searchLocations(silent = false) {
  const q = locationQuery.value.trim()
  if (!q) return
  isSearchingLocation.value = true
  try {
    const accId = await ensureComposerAccountId()
    const res = await fetch(`https://api.ixiera.online/api/v1/threads-extra/locations/search?account_id=${accId}&q=${encodeURIComponent(q)}`)
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal mencari lokasi')
    const rawLocs = data.locations || []
    const qLower = q.toLowerCase()
    locationResults.value = [...rawLocs].sort((a: any, b: any) => {
      const aMatch = `${a.name} ${a.city}`.toLowerCase().includes(qLower) ? 0 : 1
      const bMatch = `${b.name} ${b.city}`.toLowerCase().includes(qLower) ? 0 : 1
      return aMatch - bMatch
    })
    if (!silent && locationResults.value.length === 0) {
      showToast('Lokasi tidak ditemukan, coba kata kunci lain.', 'info')
    }
  } catch (err: any) {
    if (!silent) showToast(err.message || 'Gagal mencari lokasi', 'error')
  } finally {
    isSearchingLocation.value = false
  }
}

function selectLocation(loc: any) {
  selectedLocation.value = loc
  locationResults.value = []
}

function clearSelectedLocation() {
  selectedLocation.value = null
  locationQuery.value = ''
  locationResults.value = []
}
const isSaving = ref(false)
const isChecking = ref(false)   
const isDeepScoring = ref(false)                                   
const showAiPanel = ref(true)
const aiTopic = ref('')
const aiTone = ref('Educational & Casual Insight')
const customPrompt = ref('')
const isGenerating = ref(false)
const aiResults = ref<any[]>([])
const targetLength = ref('')
const currentAiIndex = ref(0)

function closeAiResults() {
  aiResults.value = []
  currentAiIndex.value = 0
}

function nextAi() {
  if (currentAiIndex.value < aiResults.value.length - 1) {
    currentAiIndex.value++
  }
}

function prevAi() {
  if (currentAiIndex.value > 0) {
    currentAiIndex.value--
  }
}

function applyCurrentAi() {
  const current = aiResults.value[currentAiIndex.value]
  if (current) {
    applyAiDraft(current.content)
    // Slider tetap tampil — user close manual via X
  }
}
const availableKnowledge = ref<{id: string, title: string, category: string}[]>([])
const selectedKnowledgeIds = ref<string[]>([])
const isKnowledgeDropdownOpen = ref(false)
const scoreResult = ref<any>(null)                                 
const aiCredits = ref(20)
const currentAccountId = ref<string | null>(null)

const aiProvider = ref('groq')
const aiModel = ref('')
const availableModels = ref<{id: string, name: string}[]>([])
const isLoadingModels = ref(false)

const customGeminiKey = ref('')
const customGroqKey = ref('')

const toneOptions = computed(() => [
  { label: t('content.composer.tones.edu'), value: 'Educational & Casual Insight' },
  { label: t('content.composer.tones.story'), value: 'Personal Storytelling' },
  { label: t('content.composer.tones.hot_take'), value: 'Hot Take & Discussion' },
  { label: t('content.composer.tones.qa'), value: 'Question / Q&A' },
  { label: t('content.composer.tones.custom'), value: 'Custom Prompt' },
])

const isUsingOwnKey = computed(() => {
  if (aiProvider.value === 'groq') return !!customGroqKey.value
  return !!customGeminiKey.value
})

function sanitizeThreadsContent(raw: string): string {
  if (!raw) return ''
  return raw
    .replace(/\r\n/g, '\n')
    .replace(/```[a-zA-Z0-9_-]*\n?/g, '')
    .replace(/```/g, '')
    .replace(/\*{3}(.+?)\*{3}/gs, '$1')
    .replace(/\*{2}(.+?)\*{2}/gs, '$1')
    .replace(/\*{2,3}/g, '')
    .replace(/^\s{0,3}#{1,6}\s+/gm, '')
    .replace(/^\s*[-=*_]{3,}\s*$/gm, '')
    .replace(/^\s*\*\s+/gm, '• ')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
}

function getSharedAiPref(accId: string | null) {
  if (!accId) return null
  try {
    const raw = localStorage.getItem(`ixiera_bulk_pref_v1_${accId}`)
    return raw ? JSON.parse(raw) : null
  } catch { return null }
}

function saveSharedAiPref(accId: string | null, provider: string, modelName: string) {
  if (!accId) return
  try {
    const prev = getSharedAiPref(accId) || {}
    localStorage.setItem(`ixiera_bulk_pref_v1_${accId}`, JSON.stringify({
      ...prev,
      provider,
      model_name: modelName,
    }))
  } catch {}
}

function splitTextIntoParts(text: string, maxLen = 480): string[] {  
  if (text.length <= maxLen) return [text]
  const paragraphs = text.split(/\n+/)
  const parts: string[] = []
  let current = ''                                                   
  for (const p of paragraphs) {
    if ((current + '\n\n' + p).trim().length <= maxLen) {                
      current = current ? current + '\n\n' + p : p
    } else {
      if (current) parts.push(current.trim())
      if (p.length <= maxLen) { current = p } 
      else {                                                             
        const sentences = p.match(/[^.!?]+[.!?]+/g) || [p]
        for (const s of sentences) {
          if ((current + ' ' + s).trim().length <= maxLen) { current = current ? current + ' ' + s : s } 
          else {
            if (current) parts.push(current.trim())                            
            current = s
          }
        }
      }
    }
  }                                                                  
  if (current) parts.push(current.trim())
  return parts
}                                                                  

function handleTextChange() { threadParts.value = splitTextIntoParts(postText.value) }
                                                                   
watch(postText, (newVal) => {
  handleTextChange()
  localStorage.setItem('ixiera_draft_text', newVal)                
})

watch(scheduledDate, (newVal) => { localStorage.setItem('ixiera_draft_time', newVal) })

watch(aiResults, (newVal) => {
  if (newVal.length === 0) {
    localStorage.removeItem('ixiera_draft_ai_results')
  } else {
    localStorage.setItem('ixiera_draft_ai_results', JSON.stringify(newVal))
  }
  if (currentAiIndex.value >= newVal.length) {
    currentAiIndex.value = 0
  }
}, { deep: true })                                                                 

const handleBeforeUnload = (event: BeforeUnloadEvent) => {
  if (isGenerating.value) {
    event.preventDefault()
    event.returnValue = 'Konten sedang digenerate. Yakin mau keluar? Token lu bisa hangus.'
  }
}

onUnmounted(() => {
  window.removeEventListener('beforeunload', handleBeforeUnload)
})

onMounted(() => {
  window.addEventListener('beforeunload', handleBeforeUnload)
  const savedAi = localStorage.getItem('ixiera_draft_ai_results')
  if (savedAi) {
    try {
      const parsed = JSON.parse(savedAi)
      if (Array.isArray(parsed) && parsed.length > 0) aiResults.value = parsed
    } catch (e) { console.error('Failed to parse AI draft', e) }
  }
  fetchKnowledge()
})


async function fetchKnowledge() {
  if (!currentAccountId.value) return
  try {
    const res = await fetch(`https://api.ixiera.online/api/v1/rag/knowledge?account_id=${currentAccountId.value}`)
    const data = await res.json()
    if (data.knowledge) availableKnowledge.value = data.knowledge
  } catch (err) { console.error('Failed to fetch knowledge:', err) }
}


watch(currentAccountId, (newVal) => {
  if (newVal) fetchKnowledge()
})

async function fetchModels() {
  if (!currentAccountId.value) return
  isLoadingModels.value = true
  try {
    const res = await fetch(`https://api.ixiera.online/api/v1/rag/models/${aiProvider.value}?account_id=${currentAccountId.value}`)
    const data = await res.json()
    if (data.models && data.models.length > 0) {
      availableModels.value = data.models.map((m: any) => ({ label: m.name, value: m.id }))
      const pref = getSharedAiPref(currentAccountId.value)
      const preferredModel = pref?.provider === aiProvider.value ? pref?.model_name : ''
      const exists = preferredModel && data.models.some((m: any) => m.id === preferredModel)
      aiModel.value = exists ? preferredModel : data.models[0].id
      saveSharedAiPref(currentAccountId.value, aiProvider.value, aiModel.value)
    } else {
      availableModels.value = []
      aiModel.value = ''
    }
  } catch (err) { console.error(err) } finally { isLoadingModels.value = false }
}

function handleProviderChange() { saveSharedAiPref(currentAccountId.value, aiProvider.value, ''); fetchModels() }
watch(aiModel, (m) => { if (m && currentAccountId.value) saveSharedAiPref(currentAccountId.value, aiProvider.value, m) })

async function generateAiIdeas() {
  if (!aiTopic.value || !aiModel.value) return
  isGenerating.value = true
  aiResults.value = []                                             
  
  const controller = new AbortController()
  const timeoutId = setTimeout(() => controller.abort(), 45000)

  try {
    const response = await fetch('https://api.ixiera.online/api/v1/rag/generate-post', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      signal: controller.signal,
      body: JSON.stringify({ 
        account_id: currentAccountId.value, 
        topic: aiTopic.value, 
        tone: aiTone.value, 
        provider: aiProvider.value,
        model_name: aiModel.value,
        custom_prompt: (() => {
          let base = aiTone.value === 'Custom Prompt' ? (customPrompt.value || '') : '';
          if (targetLength.value) base = `[TARGET LENGTH: ${targetLength.value} characters. Each post MUST fit within this range.]\n\n` + base;
          return base || undefined;
        })(),
        selected_knowledge_ids: selectedKnowledgeIds.value 
      })
    })

    clearTimeout(timeoutId)

    if (!response.ok) {
      const errData = await response.json()
      throw new Error(errData.detail || 'Failed to process draft')
    }
                                                                       
    const resData = await response.json()
    if (resData?.options) {                                              
      aiResults.value = resData.options.map((o: any) => ({ ...o, title: sanitizeThreadsContent(o.title || ''), content: sanitizeThreadsContent(o.content || '') }))
      await accountStore.fetchAccounts(true)
      if (accountStore.activeAccount) aiCredits.value = accountStore.activeAccount.credit_balance ?? aiCredits.value
      showToast('Content Plan generated!', 'success')
    }                                                                
  } catch (err: any) {
    if (err.name === 'AbortError') showToast('Request timed out.', 'error')
    else showToast('AI Generator failed: ' + err.message, 'error')
  } finally { isGenerating.value = false }
}

function applyAiDraft(content: string) {
  postText.value = sanitizeThreadsContent(content)
  showToast('AI Draft applied.', 'info')
}

function checkScore() {
  if (!postText.value.trim()) return
  isChecking.value = true
  setTimeout(() => {
    const text = postText.value.trim()
    let score = 50
    let feedback: string[] = []

    if (text.length < 50) feedback.push("Post is too short. Add more context.")
    else if (text.length > 500) { score += 10; feedback.push("Post is long. It will be split into a thread.") }
    else { score += 20; feedback.push("Optimal character length.") }

    const hookWords = ['?', 'gimana', 'menurut', 'setuju', 'pendapat', 'how', 'what', 'agree', 'think']
    if (hookWords.some(w => text.toLowerCase().includes(w))) {
      score += 15; feedback.push("Great hook! Inviting readers to reply.")
    } else feedback.push("Consider adding a question to spark discussion.")

    if (text.includes('\n')) {
      score += 10; feedback.push("Good use of line breaks.")
    } else feedback.push("Add line breaks to make it easier to read.")

    const hashtags = text.match(/#[\w]+/g) || []
    if (hashtags.length > 3) { score -= 10; feedback.push(`Too many hashtags (${hashtags.length}). Max 3.`) }

    score = Math.max(0, Math.min(100, score))
    if (score >= 80) feedback.unshift("This post looks solid!")
    scoreResult.value = { score, feedback, isAi: false }
    isChecking.value = false
  }, 600)
}

async function deepAiScore() {
  if (!postText.value.trim() || !aiModel.value) return
  isDeepScoring.value = true
  try {
    const res = await fetch('https://api.ixiera.online/api/v1/rag/score-draft', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ account_id: currentAccountId.value, text: postText.value, provider: aiProvider.value, model_name: aiModel.value })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail)

    scoreResult.value = { score: data.data.score, feedback: data.data.feedback, isAi: true }
    await accountStore.fetchAccounts(true)
    if (accountStore.activeAccount) aiCredits.value = accountStore.activeAccount.credit_balance ?? aiCredits.value
    showToast('Deep AI Analysis complete!', 'success')
  } catch (err: any) {
    showToast('Deep AI failed: ' + err.message, 'error')
  } finally { isDeepScoring.value = false }
}

async function handleFileUpload(event: Event) {
  const target = event.target as HTMLInputElement
  if (!target.files || target.files.length === 0) return

  const validFiles: File[] = []
  for (const file of Array.from(target.files).slice(0, 10)) {
    const maxBytes = file.type.startsWith('video/') ? 50 * 1024 * 1024 : 8 * 1024 * 1024
    if (file.size > maxBytes) {
      showToast(`File ${file.name} melebihi batas ukuran`, 'error')
      continue
    }
    validFiles.push(file)
  }

  if (validFiles.length === 0) return
  selectedFiles.value = [...selectedFiles.value, ...validFiles].slice(0, 10)
  selectedFile.value = selectedFiles.value[0] || null
  if (selectedFile.value) {
    mediaUrl.value = URL.createObjectURL(selectedFile.value)
  }
}

async function schedulePost() {
  if (!postText.value.trim()) { showToast('Write a post first.', 'error'); return }
  if (isUploading.value) return

  const uploadedMediaItems: { url: string; type: 'IMAGE' | 'VIDEO' }[] = []
  const filesToUpload = selectedFiles.value.length > 0
    ? selectedFiles.value
    : (selectedFile.value ? [selectedFile.value] : [])

  if (filesToUpload.length > 0) {
    isUploading.value = true
    try {
      for (const file of filesToUpload) {
        const ext = file.name.split('.').pop() || 'jpg'
        const fileName = `${currentAccountId.value || 'temp'}/${Date.now()}-${crypto.randomUUID()}.${ext}`
        const { error } = await supabase.storage.from('threads-media').upload(fileName, file)
        if (error) throw error

        const { data } = supabase.storage.from('threads-media').getPublicUrl(fileName)
        uploadedMediaItems.push({
          url: data.publicUrl,
          type: file.type.startsWith('video/') ? 'VIDEO' : 'IMAGE',
        })
      }
      if (uploadedMediaItems[0]) mediaUrl.value = uploadedMediaItems[0].url
    } catch (err: any) {
      showToast('Gagal upload media: ' + err.message, 'error')
      isUploading.value = false
      return
    }
    isUploading.value = false
  } else if (mediaUrl.value && !mediaUrl.value.startsWith('blob:')) {
    uploadedMediaItems.push({ url: mediaUrl.value, type: 'IMAGE' })
  }

  if (!scheduledDate.value) { showToast('Select a schedule time.', 'error'); return }

  const localDate = new Date(scheduledDate.value)
  if (isNaN(localDate.getTime())) { showToast('Invalid date format.', 'error'); return }
  if (localDate.getTime() <= Date.now()) { showToast('Schedule must be in the future.', 'error'); return }

  isSaving.value = true
  try {
    const partsToSchedule = threadParts.value.length > 0 ? threadParts.value : [postText.value]
    const isIgOnly = publishTarget.value.startsWith('ig:')
    const igAccountId = publishTarget.value.startsWith('ig:') || publishTarget.value.startsWith('both:')
      ? publishTarget.value.split(':')[1]
      : null

    if (igAccountId) {
      await scheduleSocialPost({
        socialAccountId: igAccountId,
        platform: 'instagram',
        caption: partsToSchedule.join('\n\n'),
        scheduledForIso: localDate.toISOString(),
        mediaItems: uploadedMediaItems,
      })
    }

    if (!isIgOnly) {
      const targetAccountId = await ensureComposerAccountId()
      let parentId = null
      for (let i = 0; i < partsToSchedule.length; i++) {
        let partMedia: Record<string, any> | null = null
        if (i === targetImagePart.value && mediaUrl.value) {
          partMedia = { url: mediaUrl.value, type: 'IMAGE' }
        }
        if (i === 0 && selectedLocation.value) {
          partMedia = { ...(partMedia || {}), location_id: selectedLocation.value.id, location_name: selectedLocation.value.name }
        }
        const { data: insertedPart, error: insertError } = await supabase.schema('threads').from('scheduled_posts').insert({
          account_id: targetAccountId, text: partsToSchedule[i], scheduled_for: localDate.toISOString(), media: partMedia,
          status: 'scheduled', share_to_instagram: i === 0 ? shareToInstagram.value : false, parent_id: parentId, sequence_number: i + 1, idempotency_key: crypto.randomUUID()
        }).select().single()

        if (insertError) throw insertError
        parentId = insertedPart.id
      }
    }

    showToast(
      igAccountId && !isIgOnly
        ? `Scheduled to Threads (${partsToSchedule.length}) + Instagram!`
        : igAccountId
          ? 'Scheduled to Instagram!'
          : `Scheduled ${partsToSchedule.length} thread(s)!`,
      'success'
    )
    postText.value = ''; mediaUrl.value = ''; selectedFile.value = null; selectedFiles.value = []; targetImagePart.value = 0; if (fileInput.value) fileInput.value.value = ''; shareToInstagram.value = false; clearSelectedLocation();
    mediaUrl.value = ''
    selectedFile.value = null
    if (fileInput.value) fileInput.value.value = ''
    localStorage.removeItem('ixiera_draft_text')                   
    
    const nextHour = new Date()
    nextHour.setHours(nextHour.getHours() + 1)
    nextHour.setMinutes(0)
    const tzOffset = nextHour.getTimezoneOffset() * 60000
    scheduledDate.value = (new Date(nextHour.getTime() - tzOffset)).toISOString().slice(0, 16)
    localStorage.setItem('ixiera_draft_time', scheduledDate.value)
  } catch (err: any) {
    showToast('Failed to schedule: ' + err.message, 'error')
  } finally { isSaving.value = false }
}

function openVisualStudio() {
  const parts = threadParts.value.length > 0 ? threadParts.value : (postText.value.trim() ? [postText.value] : [])
  const activeAcc = accountStore.accounts.find((a: any) => a.id === currentAccountId.value)
  composerStore.setStudioDraft(parts, activeAcc?.username || '')
  router.push('/content/studio')
}

onMounted(async () => {
  const acc = await accountStore.ensureActiveAccount()
  if (acc) {
    currentAccountId.value = acc.id
    aiCredits.value = acc.credit_balance ?? 20
    customGeminiKey.value = acc.custom_gemini_key || ''
    customGroqKey.value = acc.custom_groq_key || ''
    const pref = getSharedAiPref(acc.id)
    if (pref?.provider) aiProvider.value = pref.provider
    else if (acc.ai_provider) aiProvider.value = acc.ai_provider
    await fetchModels()
  }

  const savedRepurpose = localStorage.getItem('draft_repurpose')
  if (savedRepurpose) { postText.value = savedRepurpose; localStorage.removeItem('draft_repurpose') }
  const savedRepurposeImg = localStorage.getItem('draft_repurpose_image')
  if (savedRepurposeImg) { mediaUrl.value = savedRepurposeImg; localStorage.removeItem('draft_repurpose_image') }
  if (composerStore.studioGeneratedFiles && composerStore.studioGeneratedFiles.length > 0) {
    selectedFiles.value = [...composerStore.studioGeneratedFiles]
    selectedFile.value = selectedFiles.value[0]
    mediaUrl.value = URL.createObjectURL(selectedFile.value)
    composerStore.setStudioGeneratedFiles([])
  } else if (composerStore.studioGeneratedFile) {
    selectedFiles.value = [composerStore.studioGeneratedFile]
    selectedFile.value = composerStore.studioGeneratedFile
    mediaUrl.value = URL.createObjectURL(composerStore.studioGeneratedFile)
    composerStore.setStudioGeneratedFile(null)
  }
  else { const localDraftText = localStorage.getItem('ixiera_draft_text'); if (localDraftText) postText.value = localDraftText }

    // Priority 1: URL param (?scheduled=YYYY-MM-DDTHH:mm)
  const urlParams = new URLSearchParams(window.location.search)
  const urlScheduled = urlParams.get('scheduled')
  const urlTopic = urlParams.get('topic')
  const urlLength = urlParams.get('length')
  if (urlLength) targetLength.value = urlLength
  if (urlTopic) aiTopic.value = urlTopic
  if (urlScheduled) {
    scheduledDate.value = urlScheduled
    localStorage.removeItem('ixiera_draft_time')
  } else {
    // Priority 2: localStorage
    const localDraftTime = localStorage.getItem('ixiera_draft_time')
    if (localDraftTime) {
      scheduledDate.value = localDraftTime
    } else {
      // Default: 1 jam dari sekarang
      const d = new Date()
      d.setHours(d.getHours() + 1)
      d.setMinutes(0)
      const tzOffset = d.getTimezoneOffset() * 60000
      scheduledDate.value = (new Date(d.getTime() - tzOffset)).toISOString().slice(0, 16)
    }
  }
})
</script>

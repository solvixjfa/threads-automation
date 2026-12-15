import { defineStore } from 'pinia'
import { ref } from 'vue'
import { supabase } from '../lib/supabase'

export interface ScheduledPost {
  id?: string
  account_id: string
  text: string
  scheduled_for: string
  share_to_instagram?: boolean
  status?: string
}

export interface ScoreResult {
  score: number
  breakdown: Record<string, any>
  suggestions: string[]
}

export const useComposerStore = defineStore('composer', () => {
  const loading = ref(false)
  const scoring = ref(false)
  const lastScore = ref<ScoreResult | null>(null)
  const scheduledPosts = ref<ScheduledPost[]>([])
  const studioParts = ref<string[]>([])
  const studioUsername = ref<string>('')
  const studioGeneratedFile = ref<File | null>(null)
  const studioGeneratedFiles = ref<File[]>([])

  function setStudioDraft(parts: string[], username = '') {
    studioParts.value = parts.filter(p => p.trim())
    studioUsername.value = username
  }

  function setStudioGeneratedFile(file: File | null) {
    studioGeneratedFile.value = file
    studioGeneratedFiles.value = file ? [file] : []
  }

  function setStudioGeneratedFiles(files: File[]) {
    studioGeneratedFiles.value = files
    studioGeneratedFile.value = files[0] || null
  }

  async function scoreDraft(text: string, accountId: string) {
    if (!text.trim()) return
    scoring.value = true
    lastScore.value = null

    try {
      const { data, error } = await supabase.functions.invoke('score-draft', {
        body: { text, account_id: accountId }
      })

      if (error) throw error
      if (data?.result) {
        lastScore.value = {
          score: data.result.score,
          breakdown: data.result.breakdown || {},
          suggestions: data.result.suggestions || []
        }
      }
    } catch (err: any) {
      console.error('Error scoring draft:', err)
      alert('Error AI Score: ' + (err.message || 'Gagal menghubungi Edge Function score-draft'))
    } finally {
      scoring.value = false
    }
  }

  async function createScheduledPost(post: ScheduledPost) {
    loading.value = true
    try {
      const { data, error } = await supabase
        .schema('threads')
        .from('scheduled_posts')
        .insert({
          account_id: post.account_id,
          text: post.text,
          scheduled_for: post.scheduled_for,
          share_to_instagram: !!post.share_to_instagram,
          status: 'scheduled',
          idempotency_key: crypto.randomUUID()
        })
        .select('*')
        .single()

      if (error) throw error
      if (data) {
        scheduledPosts.value.unshift(data)
      }
      return { success: true }
    } catch (err: any) {
      console.error('Error scheduling post:', err)
      alert('Error Database: ' + (err.message || 'Gagal menyimpan postingan terjadwal'))
      return { success: false, error: err.message }
    } finally {
      loading.value = false
    }
  }

  async function fetchScheduledPosts(accountId: string) {
    if (!accountId) return
    loading.value = true
    try {
      const { data, error } = await supabase
        .schema('threads')
        .from('scheduled_posts')
        .select('*')
        .eq('account_id', accountId)
        .order('scheduled_for', { ascending: true })

      if (error) throw error
      if (data) {
        scheduledPosts.value = data
      }
    } catch (err: any) {
      console.error('Error fetching posts:', err)
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    scoring,
    lastScore,
    scheduledPosts,
    studioParts,
    studioUsername,
    studioGeneratedFile,
    studioGeneratedFiles,
    setStudioDraft,
    setStudioGeneratedFile,
    setStudioGeneratedFiles,
    scoreDraft,
    createScheduledPost,
    fetchScheduledPosts
  }
})

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { supabase } from '../lib/supabase'
import { useNotify } from '../composables/useNotify'

export interface SocialAccount {
  id: string
  user_id: string
  parent_account_id?: string | null
  platform: 'instagram' | 'tiktok' | 'linkedin' | 'youtube' | 'bluesky' | 'facebook'
  platform_user_id: string
  username: string | null
  display_name: string | null
  profile_picture_url: string | null
  connection_status: string
  token_expires_at: string | null
  scopes: string[]
  metadata: Record<string, any>
  kill_switch: boolean
  last_synced_at?: string | null
  last_error?: string | null
  connected_at: string
  created_at: string
}

export const useSocialAccountStore = defineStore('socialAccounts', () => {
  const accounts = ref<SocialAccount[]>([])
  const loading = ref(false)
  const initialized = ref(false)

  const instagramAccounts = computed(() =>
    accounts.value.filter(a => a.platform === 'instagram')
  )

  async function fetchSocialAccounts(force = false): Promise<SocialAccount[]> {
    if (loading.value && !force) return accounts.value
    loading.value = true
    try {
      const { data: { session } } = await supabase.auth.getSession()
      const user = session?.user
      if (!user) {
        accounts.value = []
        initialized.value = true
        return []
      }

      const { data, error } = await supabase
        .schema('threads')
        .from('social_accounts')
        .select('id, user_id, parent_account_id, platform, platform_user_id, username, display_name, profile_picture_url, connection_status, token_expires_at, scopes, metadata, kill_switch, last_synced_at, last_error, connected_at, created_at')
        .eq('user_id', user.id)
        .order('created_at', { ascending: true })

      if (error) {
        console.warn('[useSocialAccountStore] fetch error:', error.message)
        useNotify().showToast(`Gagal memuat akun sosial: ${error.message}`, 'error')
        return accounts.value
      }

      accounts.value = (data || []) as SocialAccount[]
      initialized.value = true
      return accounts.value
    } catch (err: any) {
      console.warn('[useSocialAccountStore] fetch exception:', err?.message)
      useNotify().showToast(`Gagal memuat akun sosial: ${err?.message || 'Unknown error'}`, 'error')
      return accounts.value
    } finally {
      loading.value = false
    }
  }

  async function startInstagramOAuth(redirectAfter = '/settings/integrations') {
    const { data, error } = await supabase.functions.invoke('instagram-oauth-start', {
      body: { redirect_after: redirectAfter },
    })
    if (error) throw new Error(error.message || 'Gagal memulai koneksi Instagram.')
    if (data?.error) throw new Error(data.error)
    if (!data?.url) throw new Error('URL OAuth Instagram tidak ditemukan.')
    window.location.href = data.url
  }

  async function disconnectAccount(id: string) {
    const { error } = await supabase
      .schema('threads')
      .from('social_accounts')
      .delete()
      .eq('id', id)

    if (error) throw new Error(error.message)
    accounts.value = accounts.value.filter(a => a.id !== id)
  }

  return {
    accounts,
    instagramAccounts,
    loading,
    initialized,
    fetchSocialAccounts,
    startInstagramOAuth,
    disconnectAccount,
  }
})

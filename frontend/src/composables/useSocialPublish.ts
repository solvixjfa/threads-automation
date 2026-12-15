import { supabase } from '../lib/supabase'

export interface SocialMediaItem {
  url: string
  type: 'IMAGE' | 'VIDEO'
}

export interface ScheduleSocialParams {
  socialAccountId: string
  platform: 'instagram' | 'tiktok' | 'linkedin' | 'youtube' | 'bluesky'
  caption: string
  scheduledForIso: string
  mediaItems: SocialMediaItem[]
  postType?: 'single' | 'carousel' | 'reel'
  metadata?: Record<string, any>
}

export function useSocialPublish() {
  async function scheduleSocialPost(params: ScheduleSocialParams) {
    const { data: { session } } = await supabase.auth.getSession()
    const userId = session?.user?.id
    if (!userId) throw new Error('Sesi login tidak ditemukan.')

    const cleanMedia = (params.mediaItems || []).filter(
      (m) => m && typeof m.url === 'string' && m.url.trim().length > 0
    )

    if (params.platform === 'instagram' && cleanMedia.length === 0) {
      throw new Error('Instagram membutuhkan minimal 1 gambar/video (tambahkan media atau buat slide di Visual Studio).')
    }

    const inferredType =
      params.postType ||
      (cleanMedia.length > 1
        ? 'carousel'
        : cleanMedia[0]?.type === 'VIDEO'
          ? 'reel'
          : 'single')

    const { data, error } = await supabase
      .schema('threads')
      .from('social_scheduled_posts')
      .insert({
        user_id: userId,
        social_account_id: params.socialAccountId,
        platform: params.platform,
        post_type: inferredType,
        caption: params.caption || '',
        media_items: cleanMedia,
        scheduled_for: params.scheduledForIso,
        status: 'scheduled',
        idempotency_key: crypto.randomUUID(),
        metadata: params.metadata || {},
      })
      .select()
      .single()

    if (error) throw new Error(error.message)
    return data
  }

  return { scheduleSocialPost }
}

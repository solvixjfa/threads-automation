export type PlatformKey = 'threads' | 'instagram' | 'whatsapp' | 'x' | 'tiktok' | 'linkedin'

export interface PlatformConfig {
  key: PlatformKey
  label: string
  defaultChannel: string
  badgeClass: string
  buildUrl: (handle: string) => string
}

export interface CrmLead {
  id: string
  threads_handle: string
  threads_url: string
  status?: string
  notes: string
  niche: string
  outreach_channel: string
  pain_point: string
  interest_level: string
  comm_status: string
  conversion_status: string
  last_contacted_at: string
  next_followup_at: string | null
  next_action: string
  created_at: string
}

export interface CrmInteraction {
  id: string
  lead_id: string
  interaction_date: string
  interaction_type: string
  message_sent: string
  prospect_response: string
  outcome_notes: string
  next_followup_at: string | null
}

export interface IxieraAccountMatch {
  user_id: string
  email: string
  username: string
  plan: string
  role: string
  credit_balance: number
  account_count: number
  sibling_handles: string[]
}

export interface CrmTemplateItem {
  id: string
  name: string
  category: string
  content: string
}

export const PLATFORMS: PlatformConfig[] = [
  {
    key: 'threads',
    label: 'Threads',
    defaultChannel: 'Threads DM',
    badgeClass: 'theme-bg-sec theme-border theme-text-muted',
    buildUrl: (h) => `https://www.threads.net/@${h}`,
  },
  {
    key: 'instagram',
    label: 'Instagram',
    defaultChannel: 'Instagram DM',
    badgeClass: 'bg-pink-500/15 text-pink-400 border-pink-500/30',
    buildUrl: (h) => `https://www.instagram.com/${h}/`,
  },
  {
    key: 'whatsapp',
    label: 'WhatsApp',
    defaultChannel: 'WhatsApp',
    badgeClass: 'theme-bg-sec theme-border theme-text-muted',
    buildUrl: (h) => {
      const digits = h.replace(/\D/g, '').replace(/^0/, '62')
      return `https://wa.me/${digits || h}`
    },
  },
  {
    key: 'x',
    label: 'X / Twitter',
    defaultChannel: 'X DM',
    badgeClass: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
    buildUrl: (h) => `https://x.com/${h}`,
  },
  {
    key: 'tiktok',
    label: 'TikTok',
    defaultChannel: 'TikTok DM',
    badgeClass: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
    buildUrl: (h) => `https://www.tiktok.com/@${h}`,
  },
  {
    key: 'linkedin',
    label: 'LinkedIn',
    defaultChannel: 'LinkedIn DM',
    badgeClass: 'bg-blue-500/15 text-blue-400 border-blue-500/30',
    buildUrl: (h) => `https://www.linkedin.com/in/${h}/`,
  },
]

export const CHANNEL_OPTIONS = [
  'Threads DM',
  'Threads Comment',
  'Threads Reply',
  'Instagram DM',
  'Instagram Comment',
  'X DM',
  'TikTok DM',
  'LinkedIn DM',
  'WhatsApp',
  'Cold DM',
  'Contextual Comment',
  'Contextual Reply',
  'Inbound',
  'Referral',
  'Other',
]

export const INTEREST_OPTIONS = ['Low', 'Medium', 'High']
export const COMM_STATUS_OPTIONS = ['Not Contacted', 'Contacted', 'Replied', 'No Response', 'Not Interested', 'Follow-up Needed']
export const CONV_STATUS_OPTIONS = ['Potential', 'Interested', 'Trial Started', 'Activated', 'Paid', 'Not Proceeding']
export const INTERACTION_TYPES = ['DM', 'Comment', 'Reply', 'WhatsApp']

export const FOLLOWUP_TABS = [
  { label: 'Semua', value: 'ALL' },
  { label: 'Overdue', value: 'OVERDUE' },
  { label: 'Hari Ini', value: 'TODAY' },
  { label: 'Upcoming', value: 'UPCOMING' },
  { label: 'Tanpa Jadwal', value: 'NONE' },
]

export function getPlatformConfig(key: PlatformKey): PlatformConfig {
  return PLATFORMS.find(p => p.key === key) || PLATFORMS[0]
}

export function detectLeadPlatform(lead: Pick<CrmLead, 'threads_url' | 'outreach_channel'>): PlatformKey {
  const url = (lead.threads_url || '').toLowerCase()
  const ch = (lead.outreach_channel || '').toLowerCase()
  if (url.includes('wa.me') || url.includes('whatsapp.com') || ch.includes('whatsapp')) return 'whatsapp'
  if (url.includes('instagram.com') || url.includes('ig.me') || ch.includes('instagram')) return 'instagram'
  if (url.includes('x.com') || url.includes('twitter.com') || ch.startsWith('x ') || ch === 'x dm') return 'x'
  if (url.includes('tiktok.com') || ch.includes('tiktok')) return 'tiktok'
  if (url.includes('linkedin.com') || ch.includes('linkedin')) return 'linkedin'
  return 'threads'
}

export function getLeadPlatformConfig(lead: Pick<CrmLead, 'threads_url' | 'outreach_channel'>): PlatformConfig {
  return getPlatformConfig(detectLeadPlatform(lead))
}

export function parseSocialInput(
  raw: string,
  preferredPlatform: PlatformKey = 'threads'
): { handle: string; url: string; platform: PlatformKey } {
  const cleaned = raw.trim()

  const waUrlMatch = cleaned.match(/(?:wa\.me\/|api\.whatsapp\.com\/send\?phone=)\+?([0-9]{8,16})/i)
  if (waUrlMatch?.[1]) {
    const handle = waUrlMatch[1].replace(/^0/, '62')
    return { handle, url: `https://wa.me/${handle}`, platform: 'whatsapp' }
  }

  if (preferredPlatform === 'whatsapp' || /^(?:\+62|62|0)8[0-9\s\-().]{7,16}$/.test(cleaned)) {
    const digits = cleaned.replace(/\D/g, '').replace(/^0/, '62')
    if (digits.length >= 8) {
      return { handle: digits, url: `https://wa.me/${digits}`, platform: 'whatsapp' }
    }
  }

  const threadsMatch = cleaned.match(/threads\.(?:net|com)\/@([a-zA-Z0-9._]+)/i)
  if (threadsMatch?.[1]) {
    const handle = threadsMatch[1].toLowerCase()
    return { handle, url: `https://www.threads.net/@${handle}`, platform: 'threads' }
  }

  const igDmMatch = cleaned.match(/ig\.me\/m\/([a-zA-Z0-9._]+)/i)
  if (igDmMatch?.[1]) {
    const handle = igDmMatch[1].toLowerCase()
    return { handle, url: `https://www.instagram.com/${handle}/`, platform: 'instagram' }
  }

  const igMatch = cleaned.match(/instagram\.com\/([a-zA-Z0-9._]+)/i)
  if (igMatch?.[1] && !['p', 'reel', 'reels', 'stories', 'explore', 'direct'].includes(igMatch[1].toLowerCase())) {
    const handle = igMatch[1].toLowerCase()
    return { handle, url: `https://www.instagram.com/${handle}/`, platform: 'instagram' }
  }

  const xMatch = cleaned.match(/(?:x\.com|twitter\.com)\/([a-zA-Z0-9_]+)/i)
  if (xMatch?.[1] && !['home', 'explore', 'search', 'messages', 'i', 'intent'].includes(xMatch[1].toLowerCase())) {
    const handle = xMatch[1].toLowerCase()
    return { handle, url: `https://x.com/${handle}`, platform: 'x' }
  }

  const ttMatch = cleaned.match(/tiktok\.com\/@([a-zA-Z0-9._]+)/i)
  if (ttMatch?.[1]) {
    const handle = ttMatch[1].toLowerCase()
    return { handle, url: `https://www.tiktok.com/@${handle}`, platform: 'tiktok' }
  }

  const liMatch = cleaned.match(/linkedin\.com\/in\/([a-zA-Z0-9._-]+)/i)
  if (liMatch?.[1]) {
    const handle = liMatch[1].toLowerCase()
    return { handle, url: `https://www.linkedin.com/in/${handle}/`, platform: 'linkedin' }
  }

  const handle = cleaned.replace(/^@+/, '').split('/')[0].split('?')[0].toLowerCase()
  const cfg = getPlatformConfig(preferredPlatform)
  return { handle, url: cfg.buildUrl(handle), platform: cfg.key }
}

export function getQuotaLimit(plan: string, role = 'user'): number {
  if (role === 'admin' || plan === 'agency') return 50
  if (plan === 'business') return 20
  if (plan === 'pro') return 5
  if (plan === 'starter') return 2
  if (plan === 'paid_credit') return 10
  if (plan === 'paid_byok') return 3
  return 1
}

export function formatIxieraPlan(plan: string): string {
  const labels: Record<string, string> = {
    agency: 'Agency BYOK',
    business: 'Business',
    pro: 'Pro',
    starter: 'Starter',
    paid_credit: 'Pro Token',
    paid_byok: 'Pro BYOK',
    trial: 'Trial',
  }
  return labels[plan] || 'Free'
}

export function getSuggestedConversion(lead: CrmLead, match: IxieraAccountMatch): string | null {
  if (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(match.plan) && lead.conversion_status !== 'Paid') {
    return 'Paid'
  }
  if (match.plan === 'trial' && ['Potential', 'Interested'].includes(lead.conversion_status)) {
    return 'Trial Started'
  }
  return null
}

export function getFollowUpCategory(lead: CrmLead): 'OVERDUE' | 'TODAY' | 'UPCOMING' | 'NONE' {
  if (!lead.next_followup_at) return 'NONE'
  const fuTime = new Date(lead.next_followup_at).getTime()
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 0, 0, 0).getTime()
  const endOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 23, 59, 59, 999).getTime()
  if (fuTime < startOfToday) return 'OVERDUE'
  if (fuTime <= endOfToday) return 'TODAY'
  return 'UPCOMING'
}

export function toLocalDatetimeInput(iso: string | null | undefined): string {
  if (!iso) return ''
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ''
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function fromLocalDatetimeInput(localStr: string): string | null {
  if (!localStr) return null
  const d = new Date(localStr)
  return isNaN(d.getTime()) ? null : d.toISOString()
}

export function formatRelativeTime(iso: string): string {
  if (!iso) return '-'
  const diffSec = Math.floor((Date.now() - new Date(iso).getTime()) / 1000)
  if (diffSec < 60) return 'Baru saja'
  const diffMin = Math.floor(diffSec / 60)
  if (diffMin < 60) return `${diffMin} mnt lalu`
  const diffHour = Math.floor(diffMin / 60)
  if (diffHour < 24) return `${diffHour} jam lalu`
  return `${Math.floor(diffHour / 24)} hari lalu`
}

export function formatDateTime(iso: string | null): string {
  if (!iso) return '-'
  return new Date(iso).toLocaleString('id-ID', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  })
}

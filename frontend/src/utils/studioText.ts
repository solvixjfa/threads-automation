import type { SlideItem, ThreadStack } from '../types/studio'

export function smartTruncate(text: string, maxLen: number): string {
  const withoutUrls = (text || '')
    .replace(/https?:\/\/[^\s]+/gi, '')
    .replace(/\s+/g, ' ')
    .trim()
  if (withoutUrls.length <= maxLen) return withoutUrls

  const firstSentence = withoutUrls.match(/^(.+?[.!?])(?:\s|$)/)
  if (firstSentence && firstSentence[1].length >= 24 && firstSentence[1].length <= maxLen) {
    return firstSentence[1]
  }

  const cut = withoutUrls.slice(0, maxLen)
  const lastSpace = cut.lastIndexOf(' ')
  if (lastSpace > maxLen * 0.5) {
    return cut.slice(0, lastSpace).replace(/[,;:\-]+$/, '') + '...'
  }
  return cut + '...'
}

export function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

export function formatHighlightedHtml(text: string, enabled: boolean): string {
  const safe = escapeHtml(text || '')
  if (!enabled) return safe
  return safe
    .replace(/\*([^*]+)\*/g, '<span class="studio-hl">$1</span>')
    .replace(/\b(\d+(?:[.,]\d+)?\s*(?:%|x|X|menit|jam|hari|kali|jt|rb|ribu|juta))\b/g, '<span class="studio-hl">$1</span>')
}

export function parseTextToSlide(text: string): SlideItem {
  const clean = (text || '').trim()
  const lines = clean.split('\n').map(l => l.trim()).filter(Boolean)
  if (lines.length <= 1) {
    const sentenceMatch = clean.match(/^(.+?[.!?])\s+(.+)$/s)
    if (sentenceMatch && sentenceMatch[1].length <= 115) {
      return {
        rawText: clean,
        headline: sentenceMatch[1],
        subtext: sentenceMatch[2]
      }
    }
    return {
      rawText: clean,
      headline: clean,
      subtext: ''
    }
  }
  return {
    rawText: clean,
    headline: lines[0],
    subtext: lines.slice(1).join('\n\n')
  }
}

export function formatShortDate(iso: string): string {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    return d.toLocaleDateString('id-ID', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

export async function imageUrlToDataUrl(url: string): Promise<string> {
  if (!url) return ''
  try {
    const res = await fetch(url, { mode: 'cors' })
    if (!res.ok) return ''
    const blob = await res.blob()
    return await new Promise((resolve) => {
      const reader = new FileReader()
      reader.onloadend = () => resolve((reader.result as string) || '')
      reader.onerror = () => resolve('')
      reader.readAsDataURL(blob)
    })
  } catch {
    return ''
  }
}

export function buildThreadStacks(rows: any[]): ThreadStack[] {
  const byId = new Map<string, any>()
  const childrenByParent = new Map<string, any[]>()

  for (const r of rows) {
    byId.set(r.id, r)
    if (r.parent_id) {
      const arr = childrenByParent.get(r.parent_id) || []
      arr.push(r)
      childrenByParent.set(r.parent_id, arr)
    }
  }

  const roots = rows.filter(r => !r.parent_id || !byId.has(r.parent_id))
  const stacks: ThreadStack[] = []

  for (const root of roots) {
    const chain: any[] = [root]
    let curr = root
    const visited = new Set<string>([root.id])
    while (true) {
      const kids = (childrenByParent.get(curr.id) || []).sort(
        (a, b) => (a.sequence_number || 0) - (b.sequence_number || 0)
      )
      const next = kids.find(k => !visited.has(k.id))
      if (!next) break
      visited.add(next.id)
      chain.push(next)
      curr = next
    }
    const parts = chain.map(c => (c.text || '').trim()).filter(Boolean)
    const mediaUrls = chain.map(c => (c.media && typeof c.media === 'object' ? c.media.url || null : null))
    if (parts.length > 0) {
      stacks.push({
        id: root.id,
        scheduled_for: root.scheduled_for,
        status: root.status,
        parts,
        mediaUrls
      })
    }
  }

  return stacks
}

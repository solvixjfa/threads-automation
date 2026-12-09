const PREFIX = 'ixiera_swr_v1_'

export function readSwrCache<T>(key: string, maxAgeMs = 1000 * 60 * 30): T | null {
  try {
    const raw = localStorage.getItem(PREFIX + key)
    if (!raw) return null
    const parsed = JSON.parse(raw)
    if (!parsed || Date.now() - (parsed.ts || 0) > maxAgeMs) return null
    return parsed.data as T
  } catch {
    return null
  }
}

export function writeSwrCache<T>(key: string, data: T): void {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify({ ts: Date.now(), data }))
  } catch {
    // ignore storage quota errors
  }
}

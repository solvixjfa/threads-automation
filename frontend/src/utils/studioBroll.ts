import type { BrollCategoryOption } from '../types/studio'

export const BROLL_CATEGORIES: BrollCategoryOption[] = [
  {
    id: 'workspace',
    label: 'Modern Workspace',
    query: 'minimalist desk laptop typing dark aesthetic',
    fallbackUrls: [
      'https://assets.mixkit.co/videos/preview/mixkit-hands-of-a-man-working-on-a-computer-43527-large.mp4',
      'https://assets.mixkit.co/videos/preview/mixkit-person-typing-on-a-computer-keyboard-in-a-dark-room-43531-large.mp4'
    ]
  },
  {
    id: 'coding',
    label: 'Tech & SaaS Screen',
    query: 'software developer code screen dark',
    fallbackUrls: [
      'https://assets.mixkit.co/videos/preview/mixkit-close-up-of-code-on-a-computer-screen-43534-large.mp4',
      'https://assets.mixkit.co/videos/preview/mixkit-man-working-on-his-laptop-308-large.mp4'
    ]
  },
  {
    id: 'city',
    label: 'City & Architecture',
    query: 'modern office building city night timelapse vertical',
    fallbackUrls: [
      'https://assets.mixkit.co/videos/preview/mixkit-aerial-view-of-city-traffic-at-night-11-large.mp4',
      'https://assets.mixkit.co/videos/preview/mixkit-modern-architecture-building-facade-32612-large.mp4'
    ]
  },
  {
    id: 'coffee',
    label: 'Founder Routine',
    query: 'pouring coffee notebook morning desk aesthetic',
    fallbackUrls: [
      'https://assets.mixkit.co/videos/preview/mixkit-pouring-coffee-into-a-cup-in-slow-motion-41876-large.mp4',
      'https://assets.mixkit.co/videos/preview/mixkit-writing-notes-in-a-notebook-with-a-pen-43525-large.mp4'
    ]
  }
]

// Ambil URL video B-Roll bisnis (prioritas Pexels API jika tersedia di env, lalu fallback kurasi)
export async function resolveBrollVideoUrl(categoryId: string, variantIndex = 0): Promise<string> {
  const cat = BROLL_CATEGORIES.find(c => c.id === categoryId) || BROLL_CATEGORIES[0]
  const pexelsKey = import.meta.env.VITE_PEXELS_API_KEY

  if (pexelsKey) {
    try {
      const res = await fetch(
        `https://api.pexels.com/videos/search?query=${encodeURIComponent(cat.query)}&orientation=portrait&per_page=5`,
        { headers: { Authorization: pexelsKey } }
      )
      if (res.ok) {
        const json = await res.json()
        const videos = json.videos || []
        const picked = videos[variantIndex % Math.max(1, videos.length)]
        const hdFile = picked?.video_files?.find((f: any) => f.quality === 'hd' && f.width <= 1440) || picked?.video_files?.[0]
        if (hdFile?.link) return hdFile.link
      }
    } catch {
      // Fallback ke daftar kurasi di bawah
    }
  }

  return cat.fallbackUrls[variantIndex % cat.fallbackUrls.length]
}

// Muat video ke elemen HTMLVideoElement dengan CORS-safe agar canvas tidak tainted saat direkam
export async function loadCorsSafeVideoElement(url: string): Promise<HTMLVideoElement | null> {
  if (!url) return null
  return await new Promise((resolve) => {
    const video = document.createElement('video')
    video.crossOrigin = 'anonymous'
    video.muted = true
    video.loop = true
    video.playsInline = true
    video.preload = 'auto'

    const cleanup = () => {
      video.onloadeddata = null
      video.onerror = null
    }

    video.onloadeddata = () => {
      cleanup()
      resolve(video)
    }

    video.onerror = () => {
      cleanup()
      resolve(null)
    }

    video.src = url
    video.load()
  })
}

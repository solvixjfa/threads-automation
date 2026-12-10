export interface SlideItem {
  rawText: string
  headline: string
  subtext: string
}

export interface ThreadStack {
  id: string
  scheduled_for: string
  status: string
  parts: string[]
  mediaUrls: (string | null)[]
}

export type StudioLayoutId = 'editorial' | 'thread' | 'brutalist' | 'aurora' | 'terminal' | 'magazine'
export type StudioAccentId = 'mono' | 'emerald' | 'amber' | 'cobalt' | 'crimson'
export type StudioThemeMode = 'light' | 'dark'
export type StudioFormatMode = 'story' | 'feed'

export interface DesignTemplateOption {
  id: StudioLayoutId
  code: string
  name: string
  tag: string
}

export interface AccentPresetOption {
  id: StudioAccentId
  label: string
  swatch: string
  hex: string
}

export interface BrollCategoryOption {
  id: string
  label: string
  query: string
  fallbackUrls: string[]
}

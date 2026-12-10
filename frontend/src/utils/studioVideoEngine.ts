import type { SlideItem, StudioAccentId, StudioThemeMode } from '../types/studio'
import { smartTruncate } from './studioText'

export interface RenderFrameOptions {
  ctx: CanvasRenderingContext2D
  elapsedSec: number
  slides: SlideItem[]
  secondsPerSlide: number
  theme: StudioThemeMode
  accent: StudioAccentId
  videoStyle: 'broll_editorial' | 'broll_card' | 'minimal_dark'
  displayHandle: string
  displayName: string
  avatarImg: HTMLImageElement | null
  brollVideo: HTMLVideoElement | null
  dimStrength: number // 0.35 - 0.85
}

const ACCENT_HEX: Record<StudioAccentId, string> = {
  mono: '#F6F5F0',
  emerald: '#10b981',
  amber: '#f59e0b',
  cobalt: '#3b82f6',
  crimson: '#ef4444'
}

function roundRectPath(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  ctx.beginPath()
  ctx.moveTo(x + r, y)
  ctx.lineTo(x + w - r, y)
  ctx.quadraticCurveTo(x + w, y, x + w, y + r)
  ctx.lineTo(x + w, y + h - r)
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
  ctx.lineTo(x + r, y + h)
  ctx.quadraticCurveTo(x, y + h, x, y + h - r)
  ctx.lineTo(x, y + r)
  ctx.quadraticCurveTo(x, y, x + r, y)
  ctx.closePath()
}

function wrapCanvasText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number): string[] {
  const clean = (text || '').replace(/https?:\/\/[^\s]+/gi, '').replace(/\*/g, '').trim()
  if (!clean) return []
  const paragraphs = clean.split('\n')
  const lines: string[] = []

  for (const para of paragraphs) {
    const words = para.split(/\s+/).filter(Boolean)
    if (words.length === 0) continue
    let currentLine = words[0]
    for (let i = 1; i < words.length; i++) {
      const testLine = currentLine + ' ' + words[i]
      if (ctx.measureText(testLine).width <= maxWidth) {
        currentLine = testLine
      } else {
        lines.push(currentLine)
        currentLine = words[i]
      }
    }
    lines.push(currentLine)
  }
  return lines
}

// Menggambar video footage secara cover (crop proporsional ke 1080x1920)
function drawCoverVideo(ctx: CanvasRenderingContext2D, video: HTMLVideoElement, W: number, H: number, zoomFactor = 1.03) {
  const vw = video.videoWidth || 1080
  const vh = video.videoHeight || 1920
  const scale = Math.max(W / vw, H / vh) * zoomFactor
  const dw = vw * scale
  const dh = vh * scale
  const dx = (W - dw) / 2
  const dy = (H - dh) / 2
  ctx.drawImage(video, dx, dy, dw, dh)
}

export function drawBusinessReelFrame(opts: RenderFrameOptions) {
  const {
    ctx,
    elapsedSec,
    slides,
    secondsPerSlide,
    theme,
    accent,
    videoStyle,
    displayHandle,
    displayName,
    avatarImg,
    brollVideo,
    dimStrength
  } = opts

  const W = 1080
  const H = 1920
  const totalSlides = Math.max(1, slides.length)
  const totalDur = totalSlides * secondsPerSlide
  const clampedTime = Math.min(elapsedSec, totalDur - 0.001)

  const slideIdx = Math.min(totalSlides - 1, Math.floor(clampedTime / secondsPerSlide))
  const localT = clampedTime - slideIdx * secondsPerSlide
  const slideProgress = Math.min(1, Math.max(0, localT / secondsPerSlide))

  // Smooth fade & subtle rise (tenang & cinematic, tanpa pantulan BPM)
  const fadeIn = Math.min(1, localT / 0.45)
  const fadeOut = localT > secondsPerSlide - 0.35 ? Math.max(0, (secondsPerSlide - localT) / 0.35) : 1
  const alpha = Math.min(fadeIn, fadeOut)
  const easeOut = 1 - Math.pow(1 - fadeIn, 3)
  const slideRiseY = (1 - easeOut) * 38

  const hasFootage = Boolean(brollVideo && brollVideo.readyState >= 2 && videoStyle !== 'minimal_dark')
  const isDarkSurface = hasFootage || theme === 'dark'

  const accentHex = accent === 'mono' ? (isDarkSurface ? '#F6F5F0' : '#141414') : ACCENT_HEX[accent]
  const accentFg = accent === 'mono' ? (isDarkSurface ? '#0B0B0B' : '#F6F5F0') : '#FFFFFF'
  const textPrimary = isDarkSurface ? '#FFFFFF' : '#141414'
  const textSecondary = isDarkSurface ? 'rgba(255,255,255,0.82)' : '#484844'
  const borderColor = isDarkSurface ? 'rgba(255,255,255,0.22)' : '#D4D2C8'

  ctx.save()

  // 1. LAYER BACKGROUND: Business B-Roll Footage atau Clean Editorial Studio
  if (hasFootage && brollVideo) {
    const slowZoom = 1.02 + (elapsedSec / Math.max(1, totalDur)) * 0.06
    drawCoverVideo(ctx, brollVideo, W, H, slowZoom)

    // Cinematic Vignette & Contrast Overlay agar teks putih super tajam
    const grad = ctx.createLinearGradient(0, 0, 0, H)
    grad.addColorStop(0, `rgba(8, 10, 14, ${Math.min(0.92, dimStrength + 0.12)})`)
    grad.addColorStop(0.45, `rgba(8, 10, 14, ${dimStrength})`)
    grad.addColorStop(1, `rgba(8, 10, 14, ${Math.min(0.95, dimStrength + 0.18)})`)
    ctx.fillStyle = grad
    ctx.fillRect(0, 0, W, H)
  } else {
    ctx.fillStyle = theme === 'dark' ? '#0B0B0B' : '#F6F5F0'
    ctx.fillRect(0, 0, W, H)

    // Ambient lighting halus
    const rad = ctx.createRadialGradient(W * 0.25, H * 0.2, 60, W * 0.5, H * 0.5, 1150)
    rad.addColorStop(0, theme === 'dark' ? 'rgba(255,255,255,0.06)' : 'rgba(20,20,20,0.04)')
    rad.addColorStop(1, 'transparent')
    ctx.fillStyle = rad
    ctx.fillRect(0, 0, W, H)
  }

  // 2. TOP STORY PROGRESS BAR
  const barTop = 64
  const barGap = 12
  const barMargin = 68
  const barTotalW = W - barMargin * 2
  const singleBarW = (barTotalW - barGap * (totalSlides - 1)) / totalSlides

  for (let i = 0; i < totalSlides; i++) {
    const bx = barMargin + i * (singleBarW + barGap)
    ctx.fillStyle = isDarkSurface ? 'rgba(255,255,255,0.24)' : 'rgba(20,20,20,0.14)'
    roundRectPath(ctx, bx, barTop, singleBarW, 7, 3.5)
    ctx.fill()

    const fillW = i < slideIdx ? singleBarW : i === slideIdx ? singleBarW * slideProgress : 0
    if (fillW > 0) {
      ctx.fillStyle = accentHex
      roundRectPath(ctx, bx, barTop, fillW, 7, 3.5)
      ctx.fill()
    }
  }

  // 3. HEADER PROFIL THREADS
  const headerY = 122
  ctx.save()
  ctx.beginPath()
  ctx.arc(104, headerY + 34, 34, 0, Math.PI * 2)
  ctx.closePath()
  ctx.fillStyle = isDarkSurface ? '#FFFFFF' : '#141414'
  ctx.fill()

  if (avatarImg) {
    ctx.save()
    ctx.clip()
    ctx.drawImage(avatarImg, 70, headerY, 68, 68)
    ctx.restore()
  } else {
    const initials = displayHandle.replace('@', '').slice(0, 2).toUpperCase() || 'IX'
    ctx.fillStyle = isDarkSurface ? '#0B0B0B' : '#F6F5F0'
    ctx.font = 'bold 26px sans-serif'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(initials, 104, headerY + 35)
  }

  ctx.textAlign = 'left'
  ctx.textBaseline = 'alphabetic'
  ctx.fillStyle = textPrimary
  ctx.font = 'bold 34px system-ui, -apple-system, sans-serif'
  ctx.fillText(displayHandle, 158, headerY + 32)

  ctx.fillStyle = textSecondary
  ctx.font = '500 22px monospace'
  ctx.fillText(displayName || 'Business Note', 158, headerY + 62)

  const badgeText = totalSlides > 1 ? `PART ${String(slideIdx + 1).padStart(2, '0')} / ${String(totalSlides).padStart(2, '0')}` : 'THREADS'
  ctx.font = 'bold 21px monospace'
  const badgeW = ctx.measureText(badgeText).width + 48
  const badgeX = W - 68 - badgeW
  ctx.fillStyle = isDarkSurface ? 'rgba(255,255,255,0.12)' : '#FFFFFF'
  roundRectPath(ctx, badgeX, headerY + 6, badgeW, 52, 26)
  ctx.fill()
  ctx.strokeStyle = borderColor
  ctx.lineWidth = 2
  ctx.stroke()
  ctx.fillStyle = textPrimary
  ctx.textAlign = 'center'
  ctx.fillText(badgeText, badgeX + badgeW / 2, headerY + 39)
  ctx.restore()

  // 4. KONTEN UTAMA SLIDE (Smooth Cross-Dissolve & Rise)
  const slide = slides[slideIdx] || slides[0]
  ctx.save()
  ctx.globalAlpha = alpha
  ctx.translate(0, slideRiseY)

  if (videoStyle === 'broll_card') {
    // Gaya Frosted Glass Card di atas Business Footage
    const cardX = 68
    const cardY = 420
    const cardW = W - 136
    const cardH = 1040

    ctx.fillStyle = isDarkSurface ? 'rgba(15, 17, 22, 0.74)' : 'rgba(255, 255, 255, 0.92)'
    roundRectPath(ctx, cardX, cardY, cardW, cardH, 38)
    ctx.fill()
    ctx.strokeStyle = borderColor
    ctx.lineWidth = 2
    ctx.stroke()

    ctx.fillStyle = accentHex
    roundRectPath(ctx, cardX + 64, cardY + 64, 210, 48, 24)
    ctx.fill()
    ctx.fillStyle = accentFg
    ctx.font = 'bold 21px monospace'
    ctx.textAlign = 'center'
    ctx.fillText(slideIdx === 0 ? 'INSIGHT 01' : `PART 0${slideIdx + 1}`, cardX + 64 + 105, cardY + 95)

    ctx.textAlign = 'left'
    ctx.fillStyle = textPrimary
    ctx.font = 'bold 58px Georgia, serif'
    const headLines = wrapCanvasText(ctx, slide.headline, cardW - 128)
    let curY = cardY + 205
    for (const line of headLines.slice(0, 6)) {
      ctx.fillText(line, cardX + 64, curY)
      curY += 74
    }

    if (slide.subtext) {
      curY += 24
      ctx.fillStyle = textSecondary
      ctx.font = '400 34px system-ui, -apple-system, sans-serif'
      const subLines = wrapCanvasText(ctx, slide.subtext, cardW - 128)
      for (const line of subLines.slice(0, 8)) {
        ctx.fillText(line, cardX + 64, curY)
        curY += 50
      }
    }

    ctx.strokeStyle = borderColor
    ctx.lineWidth = 1.5
    ctx.beginPath()
    ctx.moveTo(cardX + 64, cardY + cardH - 110)
    ctx.lineTo(cardX + cardW - 64, cardY + cardH - 110)
    ctx.stroke()

    ctx.fillStyle = textSecondary
    ctx.font = '500 24px monospace'
    ctx.fillText(
      slideIdx < totalSlides - 1 ? `Lanjut ke Part ${slideIdx + 2} →` : `Simpan & ikuti ${displayHandle}`,
      cardX + 64,
      cardY + cardH - 52
    )
  } else {
    // Gaya Editorial Typography di atas Business Footage (seperti video Reels bisnis/founder)
    ctx.textAlign = 'left'

    // Garis aksen vertikal kecil di atas judul
    ctx.fillStyle = accentHex
    roundRectPath(ctx, 72, 430, 88, 8, 4)
    ctx.fill()

    ctx.fillStyle = textPrimary
    const headSize = slide.headline.length > 95 ? 64 : 78
    ctx.font = `bold ${headSize}px Georgia, serif`
    const headLines = wrapCanvasText(ctx, slide.headline, W - 144)
    let curY = 525
    for (const line of headLines.slice(0, 6)) {
      ctx.fillText(line, 72, curY)
      curY += headSize * 1.15
    }

    if (slide.subtext) {
      curY += 36
      ctx.fillStyle = textSecondary
      ctx.font = '400 36px system-ui, -apple-system, sans-serif'
      const subLines = wrapCanvasText(ctx, slide.subtext, W - 144)
      for (const line of subLines.slice(0, 8)) {
        ctx.fillText(line, 72, curY)
        curY += 54
      }
    }

    // Preview kartu selanjutnya di bawah (ringkas & tidak terpotong kata)
    const nextSlide = slides[slideIdx + 1]
    if (nextSlide) {
      const boxY = 1480
      ctx.fillStyle = isDarkSurface ? 'rgba(255,255,255,0.11)' : '#FFFFFF'
      roundRectPath(ctx, 72, boxY, W - 144, 150, 26)
      ctx.fill()
      ctx.strokeStyle = borderColor
      ctx.lineWidth = 1.5
      ctx.stroke()

      ctx.fillStyle = accentHex
      ctx.font = 'bold 20px monospace'
      ctx.fillText(`BERIKUTNYA • PART 0${slideIdx + 2}`, 108, boxY + 52)

      ctx.fillStyle = textPrimary
      ctx.font = '600 28px system-ui, -apple-system, sans-serif'
      ctx.fillText(smartTruncate(nextSlide.headline, 54), 108, boxY + 104)
    }
  }

  ctx.restore()

  // 5. FOOTER
  ctx.strokeStyle = borderColor
  ctx.lineWidth = 1.5
  ctx.beginPath()
  ctx.moveTo(72, H - 125)
  ctx.lineTo(W - 72, H - 125)
  ctx.stroke()

  ctx.fillStyle = textSecondary
  ctx.font = '500 23px monospace'
  ctx.textAlign = 'left'
  ctx.fillText(`${displayHandle} • Business Series`, 72, H - 72)

  ctx.fillStyle = textPrimary
  ctx.font = 'bold 23px monospace'
  ctx.textAlign = 'right'
  ctx.fillText(`threads.net/${displayHandle.replace('@', '')}`, W - 72, H - 72)

  ctx.restore()
}

// Musik latar ambient lembut (tanpa ketukan BPM patah-patah) + dukungan upload MP3 user
export function scheduleAmbientAudio(
  ctx: AudioContext,
  destination: AudioNode,
  durationSec: number,
  mode: 'ambient_piano' | 'warm_pad' | 'none' | 'custom',
  customBuffer: AudioBuffer | null
) {
  if (mode === 'none') return

  if (mode === 'custom' && customBuffer) {
    const src = ctx.createBufferSource()
    src.buffer = customBuffer
    src.loop = true
    const gain = ctx.createGain()
    gain.gain.setValueAtTime(0.01, ctx.currentTime)
    gain.gain.linearRampToValueAtTime(0.75, ctx.currentTime + 0.6)
    gain.gain.setValueAtTime(0.75, Math.max(ctx.currentTime + 0.6, ctx.currentTime + durationSec - 0.9))
    gain.gain.linearRampToValueAtTime(0.001, ctx.currentTime + durationSec)
    src.connect(gain)
    gain.connect(destination)
    src.start(ctx.currentTime)
    src.stop(ctx.currentTime + durationSec)
    return
  }

  const masterGain = ctx.createGain()
  masterGain.gain.setValueAtTime(0.005, ctx.currentTime)
  masterGain.gain.linearRampToValueAtTime(0.26, ctx.currentTime + 0.8)
  masterGain.gain.setValueAtTime(0.26, Math.max(ctx.currentTime + 0.8, ctx.currentTime + durationSec - 1.0))
  masterGain.gain.linearRampToValueAtTime(0.001, ctx.currentTime + durationSec)
  masterGain.connect(destination)

  const chords = [
    [220.0, 261.63, 329.63, 392.0],
    [174.61, 220.0, 261.63, 329.63],
    [261.63, 329.63, 392.0, 493.88],
    [196.0, 246.94, 293.66, 392.0]
  ]

  const barDur = 3.2
  const totalBars = Math.ceil(durationSec / barDur)

  for (let b = 0; b < totalBars; b++) {
    const barStart = ctx.currentTime + b * barDur
    const chord = chords[b % chords.length]

    for (let idx = 0; idx < chord.length; idx++) {
      const freq = chord[idx]
      const osc = ctx.createOscillator()
      const noteGain = ctx.createGain()
      osc.type = mode === 'ambient_piano' ? 'triangle' : 'sine'

      const noteStart = mode === 'ambient_piano' ? barStart + idx * 0.22 : barStart
      osc.frequency.setValueAtTime(freq, noteStart)

      noteGain.gain.setValueAtTime(0.001, noteStart)
      noteGain.gain.linearRampToValueAtTime(0.11, noteStart + 0.35)
      noteGain.gain.exponentialRampToValueAtTime(0.008, barStart + barDur)

      osc.connect(noteGain)
      noteGain.connect(masterGain)
      osc.start(noteStart)
      osc.stop(barStart + barDur + 0.05)
    }
  }
}

import { film, filmPack, type Cut } from '../data/media'

export const FILM_END = 0.9 // the picture is at rest from here on

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x))
export function smooth(a: number, b: number, x: number): number {
  const t = clamp01((x - a) / (b - a))
  return t * t * (3 - 2 * t)
}

type RGB = readonly [number, number, number]
/** Studio dark warms through leather tones into daylight. Mirrors `ground` in studio/develop.py. */
const GROUND: readonly (readonly [number, RGB])[] = [
  [0, [0x15, 0x14, 0x12]],
  [0.34, [0x3a, 0x28, 0x1f]],
  [0.68, [0xb9, 0x9c, 0x7c]],
  [1, [0xf6, 0xf3, 0xed]],
]
export function ground(p: number): string {
  const d = smooth(0.55, 0.78, p)
  for (let i = 1; i < GROUND.length; i++) {
    const [a, ca] = GROUND[i - 1]!
    const [b, cb] = GROUND[i]!
    if (d <= b) {
      const t = (d - a) / (b - a)
      return `rgb(${ca.map((c, k) => Math.round(c + (cb[k]! - c) * t)).join(' ')})`
    }
  }
  return 'rgb(246 243 237)'
}

/** Which cut to show, and how large its frame is laid out over the stage. */
export function frameBox(vw: number, vh: number) {
  const cut: Cut = vw / vh < 0.95 ? 'tall' : 'wide'
  const { width: fw, height: fh } = film[cut]
  if (cut === 'tall') {
    const height = (vw * fh) / fw
    // On squarer upright screens the close-up's seam (70% down the frame) would sit under the caption, so it rides up.
    const lift = Math.max(0, height * 0.7 - vh * 0.76)
    return { cut, width: vw, height, left: 0, top: Math.max(0, (vh - height) * 0.35), fit: 1, lift }
  }
  const k = Math.max(vw / fw, vh / fh)
  return { cut, width: fw * k, height: fh * k, left: (vw - fw * k) / 2, top: (vh - fh * k) / 2, fit: Math.min(1, vw / fw / k) * (vh < 500 ? 0.86 : 1), lift: 0 }
}
/** 1 while the camera is close, 0 while the whole piece is in view. */
const closeness = (p: number) => smooth(0.05, 0.15, p) * (1 - smooth(0.5, 0.7, p))
/** Close views fill the stage; whole-product views fit inside it, so nothing is cropped on squarer screens. */
export function frameTransform(p: number, box: { fit: number; lift: number }): string {
  const c = closeness(p)
  return `translate3d(0,${(-box.lift * c).toFixed(1)}px,0) scale(${(box.fit + (1 - box.fit) * c).toFixed(4)})`
}

/** Frames kept decoded on either side of the playhead. Phones drop decoded pictures, and decoding one mid-scroll drops a frame. */
const AHEAD = 7

/**
 * Streams a film from its pack (studio/pack.py), coarse frames first, so scrubbing works after the first few
 * arrive and sharpens as the rest follow. If the pack cannot be had, the stage keeps its opening and closing pictures. Frames near the playhead are
 * held ready to draw, so painting one costs a copy and never a decode.
 */
export class Reel {
  private readonly images = new Map<number, HTMLImageElement>()
  private readonly ready = new Map<number, ImageBitmap>()
  private readonly decoding = new Set<number>()
  private readonly ctx: CanvasRenderingContext2D | null
  private readonly request = new AbortController()
  private readonly last: number
  private shown = -1
  private wanted = 0
  private heading = 1
  private alive = true
  private readonly cut: Cut
  private readonly onFirstPaint: () => void

  constructor(canvas: HTMLCanvasElement, cut: Cut, finish: string, start: number, onFirstPaint: () => void) {
    this.cut = cut
    this.onFirstPaint = onFirstPaint
    const { width, height, frames } = film[cut]
    if (canvas.width !== width || canvas.height !== height) {
      // Resizing clears the canvas, so only do it when the cut really changes.
      canvas.width = width
      canvas.height = height
      delete canvas.dataset.ready
    }
    this.ctx = canvas.getContext('2d')
    this.last = frames - 1
    this.wanted = start
    this.load(filmPack(cut, finish)).catch(() => {})
  }

  private async load(url: string): Promise<void> {
    const res = await fetch(url, { signal: this.request.signal })
    if (!res.ok || !res.body) return
    const reader = res.body.getReader()
    let bytes = new Uint8Array(1 << 16)
    let size = 0
    /** Reads on until `n` bytes are in hand. */
    const upTo = async (n: number): Promise<boolean> => {
      while (size < n) {
        const { done, value } = await reader.read()
        if (done) return false
        if (size + value.length > bytes.length) {
          const more = new Uint8Array(Math.max(bytes.length * 2, size + value.length))
          more.set(bytes.subarray(0, size))
          bytes = more
        }
        bytes.set(value, size)
        size += value.length
      }
      return true
    }
    const word = (i: number) => new DataView(bytes.buffer).getUint32(i * 4, true)
    if (!(await upTo(4))) return
    const count = word(0)
    if (count > this.last + 1 || !(await upTo(4 + count * 8))) return // not a film
    const list = Array.from({ length: count }, (_, k) => [word(1 + k * 2), word(2 + k * 2)] as const)
    let at = 4 + count * 8
    for (const [i, length] of list) {
      if (!(await upTo(at + length))) return
      await this.add(i, new Blob([bytes.slice(at, at + length)], { type: 'image/webp' }))
      if (!this.alive) return
      at += length
    }
  }

  private async add(i: number, picture: Blob): Promise<void> {
    const img = new Image()
    img.decoding = 'async'
    img.src = URL.createObjectURL(picture)
    try {
      await img.decode()
    } catch {
      return URL.revokeObjectURL(img.src) // a damaged frame is skipped; its neighbours cover for it
    }
    if (!this.alive) return URL.revokeObjectURL(img.src)
    this.images.set(i, img)
    if (this.shown < 0 || Math.abs(i - this.wanted) < Math.abs(this.shown - this.wanted)) this.draw(this.wanted)
    else this.prepare()
  }

  private nearest(target: number): number {
    for (let d = 0; d <= this.last; d++) {
      if (this.images.has(target - d)) return target - d
      if (this.images.has(target + d)) return target + d
    }
    return -1
  }

  /** Decodes the frames about to be needed, those ahead of the scroll first, and lets go of the ones left behind. */
  private prepare(): void {
    if (typeof createImageBitmap !== 'function') return
    for (const [i, bitmap] of this.ready) {
      if (Math.abs(i - this.wanted) > AHEAD + 2) {
        bitmap.close()
        this.ready.delete(i)
      }
    }
    for (let d = 0; d <= AHEAD; d++) {
      for (const i of d ? [this.wanted + d * this.heading, this.wanted - d * this.heading] : [this.wanted]) {
        const img = this.images.get(i)
        if (!img || this.ready.has(i) || this.decoding.has(i)) continue
        if (this.decoding.size >= 4) return
        this.decoding.add(i)
        createImageBitmap(img)
          .then((bitmap) => {
            if (this.alive && Math.abs(i - this.wanted) <= AHEAD + 2) this.ready.set(i, bitmap)
            else bitmap.close()
          })
          .catch(() => {}) // the plain picture is drawn instead
          .finally(() => {
            this.decoding.delete(i)
            if (this.alive) this.prepare()
          })
      }
    }
  }

  draw(target: number): void {
    if (target !== this.wanted) this.heading = target > this.wanted ? 1 : -1
    this.wanted = target
    const i = this.nearest(target)
    if (i < 0 || i === this.shown || !this.ctx) return
    const first = this.shown < 0
    this.shown = i
    const { width, height } = film[this.cut]
    this.ctx.clearRect(0, 0, width, height)
    this.ctx.drawImage(this.ready.get(i) ?? this.images.get(i)!, 0, 0, width, height)
    this.prepare()
    if (first) this.onFirstPaint()
  }

  frameAt = (p: number) => Math.round(clamp01(p / FILM_END) * this.last)

  stop(): void {
    this.alive = false
    this.request.abort()
    for (const img of this.images.values()) URL.revokeObjectURL(img.src)
    this.images.clear()
    for (const bitmap of this.ready.values()) bitmap.close()
    this.ready.clear()
  }
}

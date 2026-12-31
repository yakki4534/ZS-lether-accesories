import { film, filmPack, type Cut } from '../data/media'
import { PACE } from '../data/pace'

export const FILM_END = 0.9 // the picture is at rest from here on

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x))
export function smooth(a: number, b: number, x: number): number {
  const t = clamp01((x - a) / (b - a))
  return t * t * (3 - 2 * t)
}

/** Turns distance scrolled (0 to 1) into film position, so the picture moves at an even speed under the finger. */
export function pace(cut: Cut, x: number): number {
  const at = PACE[cut]
  const last = at.length - 1
  if (x >= at[last]!) return FILM_END + ((x - at[last]!) / (1 - at[last]!)) * (1 - FILM_END)
  let k = 1
  while (at[k]! < x) k++
  return (k - 1 + (x - at[k - 1]!) / (at[k]! - at[k - 1]!)) * (FILM_END / last)
}

/** A playhead on a soft spring: it follows the finger closely, never jerks, and never races through the film. */
export class Playhead {
  at = 0
  private speed = 0
  follow(target: number, ms: number): void {
    const gap = this.at - target
    const pull = (this.speed + gap / SPRING_MS) * ms
    const fade = Math.exp(-ms / SPRING_MS)
    const next = target + (gap + pull) * fade
    const most = ms / QUICKEST_MS
    const step = Math.min(most, Math.max(-most, next - this.at))
    this.speed = step === next - this.at ? (this.speed - pull / SPRING_MS) * fade : step / ms
    this.at += step
    if (Math.abs(this.at - target) < 0.0002 && Math.abs(this.speed) < 0.00001) this.jump(target)
  }
  jump(target: number): void {
    this.at = target
    this.speed = 0
  }
}
const SPRING_MS = 80
/** However hard the flick, the whole film takes at least this long. */
const QUICKEST_MS = 1500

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

/** In the last upright frame, the top and foot of the piece as fractions of the frame's height. */
export const PIECE = { top: 0.157, foot: 0.497 }
/** CSS turns the frame about this height (see .film). */
const AXIS = 0.6

/** Which cut to show, and how large its frame is laid out over the stage. */
export function frameBox(vw: number, vh: number) {
  const cut: Cut = vw / vh < 0.95 ? 'tall' : 'wide'
  const { width: fw, height: fh } = film[cut]
  if (cut === 'tall') {
    const height = (vw * fh) / fw
    // On squarer upright screens the close-up's seam (70% down the frame) would sit under the caption, so it rides up.
    // On taller ones there is space above the frame, so it rides up to run off the top of the screen.
    const top = Math.max(0, (vh - height) * 0.35)
    const lift = Math.max(top, height * 0.7 - vh * 0.76)
    // At rest the introduction stands below the piece. On short screens the piece moves up, then shrinks, to leave it room.
    const words = vw >= 600 ? 236 + vh * 0.05 : vh > 600 ? 288 : 256
    const foot = Math.min(PIECE.foot * height, vh - words - top)
    const small = clamp01((foot + top - 68) / ((PIECE.foot - PIECE.top) * height))
    return { cut, width: vw, height, left: 0, top, fit: 1, lift, small, rise: height * (AXIS - (AXIS - PIECE.foot) * small) - foot }
  }
  const k = Math.max(vw / fw, vh / fh)
  return { cut, width: fw * k, height: fh * k, left: (vw - fw * k) / 2, top: (vh - fh * k) / 2, fit: Math.min(1, vw / fw / k) * (vh < 500 ? 0.86 : 1), lift: 0, small: 1, rise: 0 }
}
/** 1 while the camera is close, 0 while the whole piece is in view. */
const closeness = (p: number) => smooth(0.05, 0.15, p) * (1 - smooth(0.5, 0.7, p))
/** Close views more than fill the stage, which hides the slivers a carried frame leaves at its edges; whole-product views fit inside it, so nothing is cropped on squarer screens. */
export function frameTransform(p: number, box: { fit: number; lift: number; small: number; rise: number }): string {
  const c = closeness(p)
  const rest = smooth(0.68, 0.84, p)
  return `translate3d(0,${(-box.lift * c - box.rise * rest).toFixed(1)}px,0) scale(${(box.fit + (1.03 - box.fit) * c - (1 - box.small) * rest).toFixed(4)})`
}

/**
 * Frames kept decoded around the playhead. The rest stay compressed: a decoded frame is over a hundred times larger,
 * and a phone closes a page that holds too many.
 */
const AHEAD = 6
const BEHIND = 2
/** Frames further apart than this are too different to be drawn as one. */
const NEAR = 4

/** A 2D affine map, a b c d e f, in fractions of the frame. */
export type Warp = readonly [number, number, number, number, number, number]
interface Frame {
  /** Its film position. */
  p: number
  /** Where the leather sits in it. See studio/pace.py. */
  warp: Warp
  file?: Blob
}

type Picture = ImageBitmap | HTMLImageElement
async function decode(file: Blob): Promise<Picture> {
  if (typeof createImageBitmap === 'function') return createImageBitmap(file)
  const img = new Image()
  img.src = URL.createObjectURL(file)
  await img.decode().finally(() => URL.revokeObjectURL(img.src))
  return img
}
const release = (p: Picture): void => void ('close' in p && p.close())

/** The map that carries a picture from where the leather was to where it is now: `to` after the inverse of `from`. */
export function carry(from: Warp, to: Warp): Warp {
  const [a, b, c, d, e, f] = from
  const det = a * d - b * c
  const ia = d / det
  const ib = -b / det
  const ic = -c / det
  const id = a / det
  const ie = -(ia * e + ic * f)
  const jf = -(ib * e + id * f)
  const [A, B, C, D, E, F] = to
  return [A * ia + C * ib, B * ia + D * ib, A * ic + C * id, B * ic + D * id, A * ie + C * jf + E, B * ie + D * jf + F]
}

/**
 * Streams a film from its pack (studio/pack.py), coarse frames first, so scrubbing works after the first few
 * arrive and sharpens as the rest follow. If the pack cannot be had, the stage keeps its opening and closing pictures.
 *
 * Between two frames, both are carried to the exact position the camera would have had and dissolved into one another,
 * so the picture moves with every pixel scrolled and not only when the next frame is due.
 */
export class Reel {
  private frames: Frame[] = []
  private readonly ready = new Map<number, Picture>()
  private readonly decoding = new Set<number>()
  private readonly ctx: CanvasRenderingContext2D | null
  private readonly request = new AbortController()
  private shown = ''
  private wanted: number
  private resting = false
  private heading = 1
  private alive = true
  private readonly canvas: HTMLCanvasElement
  private readonly onFirstPaint: () => void

  constructor(canvas: HTMLCanvasElement, cut: Cut, finish: string, start: number, onFirstPaint: () => void) {
    this.canvas = canvas
    this.onFirstPaint = onFirstPaint
    this.ctx = canvas.getContext('2d')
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
    if (!(await upTo(4))) return
    const count = new DataView(bytes.buffer).getUint32(0, true)
    if (count > 999 || !(await upTo(4 + count * HEAD))) return // not a film
    const view = new DataView(bytes.buffer)
    const list = Array.from({ length: count }, (_, k) => {
      const n = (i: number) => view.getFloat32(4 + k * HEAD + i * 4, true)
      const frame: Frame = { p: n(0), warp: [n(1), n(2), n(3), n(4), n(5), n(6)] }
      return { frame, length: view.getUint32(4 + k * HEAD + 28, true) }
    })
    this.frames = list.map((x) => x.frame).sort((a, b) => a.p - b.p)
    let at = 4 + count * HEAD
    for (const { frame, length } of list) {
      if (!(await upTo(at + length))) return
      frame.file = new Blob([bytes.slice(at, at + length)], { type: 'image/webp' })
      if (!this.alive) return
      if (!this.resting) this.prepare()
      at += length
    }
  }

  /** The last frame at or before the wanted position. */
  private here(): number {
    let k = 0
    while (k < this.frames.length - 1 && this.frames[k + 1]!.p <= this.wanted) k++
    return k
  }

  /** The arrived frames worth holding decoded, nearest first: more of them on the side the scroll is heading. */
  private useful(): number[] {
    const { frames, heading } = this
    const k = this.here()
    const side = (from: number, step: number, most: number) => {
      const out: number[] = []
      for (let i = from; i >= 0 && i < frames.length && out.length < most; i += step) if (frames[i]!.file) out.push(i)
      return out
    }
    const up = side(k + 1, 1, heading > 0 ? AHEAD : BEHIND)
    const down = side(k, -1, heading > 0 ? BEHIND : AHEAD)
    return [...up, ...down].sort((a, b) => Math.abs(a - k - 0.5) - Math.abs(b - k - 0.5))
  }

  private prepare(): void {
    const useful = this.useful()
    for (const [i, picture] of this.ready) {
      if (useful.includes(i)) continue
      release(picture)
      this.ready.delete(i)
    }
    for (const i of useful) {
      if (this.ready.has(i) || this.decoding.has(i)) continue
      if (this.decoding.size >= 3) return
      this.decoding.add(i)
      decode(this.frames[i]!.file!)
        .then((picture) => {
          if (!this.alive || this.resting || !this.useful().includes(i)) return release(picture)
          this.ready.set(i, picture)
          this.paint()
        })
        .catch(() => {
          const frame = this.frames[i]
          if (frame) delete frame.file // a damaged frame is skipped; its neighbours cover for it
        })
        .finally(() => {
          this.decoding.delete(i)
          if (this.alive && !this.resting) this.prepare()
        })
    }
  }

  /** Where the leather is at film position p, from the two frames around it, loaded or not. */
  private warpAt(p: number, k: number): Warp {
    const a = this.frames[k]!
    const b = this.frames[k + 1]
    if (!b) return a.warp
    const t = clamp01((p - a.p) / (b.p - a.p))
    return a.warp.map((v, i) => v + (b.warp[i]! - v) * t) as unknown as Warp
  }

  draw(p: number): void {
    if (p !== this.wanted) this.heading = p > this.wanted ? 1 : -1
    this.wanted = p
    this.resting = false
    this.paint()
    this.prepare()
  }

  /** Lets go of every decoded frame while the film is out of sight. The picture on the canvas stays. */
  rest(): void {
    this.resting = true
    for (const picture of this.ready.values()) release(picture)
    this.ready.clear()
  }

  private paint(): void {
    const { ctx, frames, canvas, ready, wanted: p } = this
    if (!ctx || !ready.size) return
    const k = this.here()
    const i = Math.max(-1, ...[...ready.keys()].filter((n) => n <= k))
    const j = Math.min(frames.length, ...[...ready.keys()].filter((n) => n > k))
    const a = frames[i]
    const b = frames[j]
    const parts: [number, number][] = [] // which frames, and how much of each
    if (a && b && j - i <= NEAR) {
      const t = clamp01((p - a.p) / (b.p - a.p))
      if (t < 0.999) parts.push([i, 1 - t])
      if (t > 0.001) parts.push([j, t])
    } else parts.push([!b || (a && p - a.p < b.p - p) ? i : j, 1])
    const key = `${parts.join()}@${parts.length > 1 ? p.toFixed(5) : ''}`
    if (key !== this.shown) {
      const first = !this.shown
      this.shown = key
      const some = ready.get(a ? i : j)!
      const w = 'naturalWidth' in some ? some.naturalWidth : some.width
      const h = 'naturalHeight' in some ? some.naturalHeight : some.height
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w
        canvas.height = h
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0)
      ctx.clearRect(0, 0, w, h)
      ctx.globalCompositeOperation = 'lighter' // the shares add up to one whole picture, shadows included
      const now = this.warpAt(p, k)
      const place = (n: number, share: number) => {
        ctx.globalAlpha = share
        ctx.drawImage(ready.get(n)!, 0, 0, w, h)
      }
      if (parts.length === 1) place(parts[0]![0], 1)
      else {
        const maps = parts.map(([n]) => {
          const [m11, m12, m21, m22, dx, dy] = carry(frames[n]!.warp, now)
          return new DOMMatrix([m11, (m12 * h) / w, (m21 * w) / h, m22, dx * w, dy * h])
        })
        parts.forEach(([n, share], x) => {
          const other = 1 - x
          ctx.setTransform(maps[x])
          place(n, share)
          // Where the other frame has run out of picture, this one fills in for it.
          ctx.save()
          ctx.setTransform(1, 0, 0, 1, 0, 0)
          ctx.beginPath()
          ctx.rect(0, 0, w, h)
          ctx.setTransform(maps[other])
          ctx.rect(0, 0, w, h)
          ctx.clip('evenodd')
          ctx.setTransform(maps[x])
          place(n, parts[other]![1])
          ctx.restore()
        })
      }
      if (first) this.onFirstPaint()
    }
  }

  stop(): void {
    this.alive = false
    this.request.abort()
    this.rest()
    this.frames = []
  }
}
/** Bytes that describe one frame at the head of a pack. */
const HEAD = 32

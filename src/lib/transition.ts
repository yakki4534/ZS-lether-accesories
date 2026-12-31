import { flushSync } from 'react-dom'

const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
const EASE = 'cubic-bezier(0.3, 0.1, 0.1, 1)'

export interface Moving {
  /** The picture that is leaving, if it is on screen. */
  from?: Element | null | undefined
  /** Finds the same picture on the page that is arriving. */
  to?: () => Element | null | undefined
}

interface Seen {
  img: HTMLImageElement
  left: number
  top: number
  width: number
  height: number
}
/** The picture inside an element, and exactly where it is drawn, if any of it is on screen. */
function seen(el: Element | null | undefined): Seen | null {
  const img = el instanceof HTMLImageElement ? el : el?.querySelector<HTMLImageElement>('img:last-of-type')
  const box = img?.getBoundingClientRect()
  if (!img || !box?.width || box.bottom < 0 || box.top > innerHeight) return null
  const fit = Math.min(box.width / (img.naturalWidth || 1), box.height / (img.naturalHeight || 1))
  const width = img.naturalWidth ? img.naturalWidth * fit : box.width
  const height = img.naturalHeight ? img.naturalHeight * fit : box.height
  return { img, left: box.left + (box.width - width) / 2, top: box.top + (box.height - height) / 2, width, height }
}

/** A copy of a picture, drawn at once from the pixels already on screen. A second <img> could blink while it loads. */
function lift({ img, left, top, width, height }: Seen): HTMLCanvasElement | null {
  if (!img.complete || !img.naturalWidth) return null
  const copy = document.createElement('canvas')
  copy.width = Math.min(img.naturalWidth, 900)
  copy.height = Math.round((copy.width * img.naturalHeight) / img.naturalWidth)
  copy.getContext('2d')?.drawImage(img, 0, 0, copy.width, copy.height)
  copy.className = 'flight'
  Object.assign(copy.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` })
  return copy
}

const wait = (ms: number) => new Promise<void>((done) => setTimeout(done, ms))

/** Finishes the page change that is under way, if there is one. */
let land: (() => void) | null = null

/**
 * Changes page in one movement: the picture that was touched stays up and travels to its new place, while the page
 * behind it passes through plain ivory. Nothing is removed before what replaces it is ready, so nothing flashes, and
 * only one picture and one flat colour move, so it is light enough for any phone.
 */
export function dissolve(change: () => void, moving: Moving = {}): void {
  land?.()
  if (calm() || document.visibilityState !== 'visible') return change()
  const from = seen(moving.from)
  const copy = from && lift(from)
  const veil = document.createElement('div')
  veil.className = 'veil'
  document.body.append(veil)
  const frameOf = ({ img }: Seen) => img.closest<HTMLElement>('.photo') ?? img
  const source = from && copy ? frameOf(from) : null
  if (copy) document.body.append(copy)
  if (source) source.style.visibility = 'hidden' // the copy stands exactly here; both at once would double the shadow

  let turned = false
  let held: HTMLElement | null = null
  const turn = () => {
    if (turned) return
    turned = true
    if (source) source.style.visibility = ''
    flushSync(change)
  }
  const clear = () => {
    if (land === clear) land = null
    turn()
    if (held) held.style.visibility = ''
    veil.remove()
    copy?.remove()
    if (copy) copy.width = 0 // hands its memory back now, not whenever the browser gets round to it
  }
  land = clear

  const run = async () => {
    // The timer is for a browser that has stopped animating: the page still changes.
    await Promise.race([veil.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 130, easing: 'ease-out', fill: 'forwards' }).finished, wait(500)])
    if (land !== clear) return
    turn()
    const lifted = veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, easing: 'ease-in-out', fill: 'forwards' }).finished
    const to = copy && seen(moving.to?.())
    if (from && copy && to) {
      held = frameOf(to)
      held.style.visibility = 'hidden'
      const there = `translate(${to.left - from.left}px, ${to.top - from.top}px) scale(${to.width / from.width}, ${to.height / from.height})`
      await Promise.race([copy.animate([{ transform: 'none' }, { transform: there }], { duration: 460, easing: EASE, fill: 'forwards' }).finished, wait(900)])
      // Once the real picture is ready to draw, it takes over within one frame.
      await Promise.race([to.img.decode().catch(() => {}), wait(1500)])
    } else {
      copy?.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' })
      await Promise.race([lifted, wait(600)])
    }
    if (land === clear) clear()
  }
  run().catch(clear)
}

/** A change within a page, such as a colour filter: only the part that changes softens. */
export function soften(change: () => void, part: () => Element | null | undefined): void {
  flushSync(change)
  if (!calm()) part()?.animate([{ opacity: 0.25 }, { opacity: 1 }], { duration: 280, easing: 'ease-out' })
}

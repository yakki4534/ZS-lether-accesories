import { flushSync } from 'react-dom'

const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
const PIECE = 'piece'

export interface Moving {
  /** The picture that is leaving, if it is on screen. */
  from?: Element | null | undefined
  /** Finds the same picture on the page that is arriving. */
  to?: () => Element | null | undefined
}

/** Phones and tablets. Their page-sized snapshots cost more memory than the browser may have to spare. */
const touch = () => matchMedia('(hover: none) and (pointer: coarse)').matches
const EASE = 'cubic-bezier(0.3, 0.1, 0.1, 1)'

/** The picture inside an element, and where it is, if any of it is on screen. */
function seen(el: Element | null | undefined): { img: HTMLImageElement; box: DOMRect } | null {
  const img = el instanceof HTMLImageElement ? el : el?.querySelector<HTMLImageElement>('img:last-of-type')
  const box = img?.getBoundingClientRect()
  return img && box && box.width && box.bottom > 0 && box.top < innerHeight ? { img, box } : null
}

/** The same movement without snapshots: one copy of the touched picture flies to its new place while the page fades in. */
function fly(change: () => void, moving: Moving): void {
  const from = seen(moving.from)
  const src = from?.img.currentSrc
  flushSync(change)
  document.querySelector('main:not([hidden])')?.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320, easing: 'ease-out' })
  const to = from && src ? seen(moving.to?.()) : null
  if (!from || !src || !to) return
  const copy = new Image()
  copy.src = src
  copy.alt = ''
  copy.setAttribute('aria-hidden', 'true')
  const { left, top, width, height } = to.box
  copy.style.cssText = `position:fixed;left:${left}px;top:${top}px;width:${width}px;height:${height}px;object-fit:contain;z-index:5;pointer-events:none;transform-origin:0 0`
  document.body.append(copy)
  to.img.style.opacity = '0'
  const done = () => {
    to.img.style.opacity = ''
    copy.remove()
  }
  copy
    .animate([{ transform: `translate(${from.box.left - left}px, ${from.box.top - top}px) scale(${from.box.width / width})` }, { transform: 'none' }], { duration: 480, easing: EASE })
    .finished.then(done, done)
}

/**
 * Runs a page change as one movement where the browser can: the picture that was touched travels to its new place
 * while everything else dissolves. Elsewhere, and for reduced motion, the change is simply immediate.
 */
export function dissolve(change: () => void, moving: Moving = {}): void {
  if (calm() || document.visibilityState !== 'visible') return change()
  if (touch()) return fly(change, moving)
  if (!document.startViewTransition) return change()
  const named: HTMLElement[] = []
  const name = (el: Element | null | undefined) => {
    if (!(el instanceof HTMLElement)) return
    const r = el.getBoundingClientRect()
    if (r.bottom < 0 || r.top > innerHeight || !r.width) return
    el.style.viewTransitionName = PIECE
    named.push(el)
  }
  name(moving.from)
  const run = document.startViewTransition(async () => {
    flushSync(change)
    for (const el of named.splice(0)) el.style.viewTransitionName = ''
    const el = moving.to?.()
    name(el)
    // Wait a moment for the arriving picture, so it does not blink in after the movement.
    const img = el instanceof HTMLImageElement ? el : el?.querySelector('img:last-of-type')
    if (img instanceof HTMLImageElement) await Promise.race([img.decode().catch(() => {}), new Promise((r) => setTimeout(r, 160))])
  })
  const tidy = () => named.forEach((el) => (el.style.viewTransitionName = ''))
  run.finished.then(tidy, tidy)
  run.ready.catch(() => {}) // skipped, for example by a second tap: the change itself has still happened
}

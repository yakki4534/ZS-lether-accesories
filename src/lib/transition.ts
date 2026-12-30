import { flushSync } from 'react-dom'

const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
const PIECE = 'piece'

export interface Moving {
  /** The picture that is leaving, if it is on screen. */
  from?: Element | null | undefined
  /** Finds the same picture on the page that is arriving. */
  to?: () => Element | null | undefined
}

/**
 * Runs a page change as one movement where the browser can: the picture that was touched travels to its new place
 * while everything else dissolves. Elsewhere, and for reduced motion, the change is simply immediate.
 */
export function dissolve(change: () => void, moving: Moving = {}): void {
  if (!document.startViewTransition || calm() || document.visibilityState !== 'visible') return change()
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

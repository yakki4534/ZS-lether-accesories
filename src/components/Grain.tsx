import { useCallback, useEffect, useRef, useState } from 'react'
import { grains, grainLight, LIGHTS, type GrainId } from '../data/media'
import { useStillEdition } from '../lib/hooks'
import { setTone } from '../lib/tone'

const TALL = '(max-aspect-ratio: 94/100)'

/**
 * One surface photographed under four lights. Blending neighbouring pictures moves the light: across the leather
 * as you scroll, or to wherever a finger or pointer goes.
 */
export function Grain({ active }: { active: boolean }) {
  const calm = useStillEdition()
  const [grain, setGrain] = useState<GrainId>('calf')
  const [near, setNear] = useState(false)
  const root = useRef<HTMLElement>(null)
  const layers = useRef<(HTMLImageElement | null)[]>([])
  const held = useRef<number | null>(null)
  const at = useRef(1.5)
  const raf = useRef(0)
  const info = grains.find((g) => g.id === grain)!

  const light = useCallback((x: number) => {
    at.current = x
    const base = Math.min(LIGHTS - 2, Math.floor(x))
    layers.current.forEach((img, i) => {
      if (img) img.style.opacity = i <= base ? '1' : i === base + 1 ? (x - base).toFixed(3) : '0'
    })
  }, [])

  // Nothing is fetched until the section is close, and nothing is kept once it is far behind.
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setNear(e!.isIntersecting), { rootMargin: '120% 0px' })
    io.observe(root.current!)
    return () => io.disconnect()
  }, [])

  useEffect(() => {
    light(at.current)
    if (calm) return
    let inView = false
    const step = () => {
      raf.current = 0
      const r = root.current!.getBoundingClientRect()
      const scrolled = Math.min(1, Math.max(0, (innerHeight - r.top) / (innerHeight + r.height)))
      const target = held.current ?? Math.min(1, Math.max(0, (scrolled - 0.18) / 0.64)) * (LIGHTS - 1)
      const gap = target - at.current
      light(Math.abs(gap) < 0.002 ? target : at.current + gap * 0.16)
      if (Math.abs(gap) >= 0.002) wake()
    }
    const wake = () => {
      if (!raf.current && inView) raf.current = requestAnimationFrame(step)
    }
    const io = new IntersectionObserver(([e]) => {
      inView = e!.isIntersecting
      wake()
    })
    const el = root.current!
    const point = (e: PointerEvent) => {
      const r = el.getBoundingClientRect()
      held.current = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)) * (LIGHTS - 1)
      wake()
    }
    const release = () => {
      held.current = null
      wake()
    }
    io.observe(el)
    addEventListener('scroll', wake, { passive: true })
    el.addEventListener('pointermove', point, { passive: true })
    el.addEventListener('pointerleave', release)
    el.addEventListener('pointercancel', release)
    el.addEventListener('pointerup', release)
    return () => {
      io.disconnect()
      cancelAnimationFrame(raf.current)
      raf.current = 0
      removeEventListener('scroll', wake)
      el.removeEventListener('pointermove', point)
      el.removeEventListener('pointerleave', release)
      el.removeEventListener('pointercancel', release)
      el.removeEventListener('pointerup', release)
    }
  }, [calm, light, near, grain])

  // The header reads the page behind it.
  useEffect(() => {
    if (!active) return
    let over = false
    const update = () => {
      const r = root.current!.getBoundingClientRect()
      const now = r.height > 0 && r.top < 32 && r.bottom > 48
      if (now !== over) setTone(now ? 'dark' : 'solid')
      over = now
    }
    update()
    addEventListener('scroll', update, { passive: true })
    return () => removeEventListener('scroll', update)
  }, [active])

  return (
    <section className="grain" ref={root} aria-labelledby="grain-title">
      <div className="grain-stack" key={grain} aria-hidden="true">
        {near &&
          Array.from({ length: LIGHTS }, (_, i) => (
            <picture key={i}>
              <source media={TALL} srcSet={grainLight(grain, 'tall', i)} width="1000" height="1500" />
              <img
                ref={(n) => {
                  layers.current[i] = n
                }}
                src={grainLight(grain, 'wide', i)}
                width="1800"
                height="1012"
                alt=""
                decoding="async"
                style={{ opacity: i <= 1 ? 1 : 0 }}
              />
            </picture>
          ))}
      </div>
      <div className="grain-copy">
        <h2 className="display-2" id="grain-title">
          Move the light.
        </h2>
        <p className="grain-line" aria-live="polite">
          {info.line}
        </p>
        <div className="grain-choice" role="group" aria-label="Choose a leather surface">
          {grains.map((g) => (
            <button key={g.id} type="button" className="filter" aria-pressed={g.id === grain} onClick={() => setGrain(g.id)}>
              <span>{g.name}</span>
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}

import { useEffect, useLayoutEffect, useRef, useState, type Ref, type RefObject } from 'react'
import { getProduct, HERO_ID, altText } from '../data/catalogue'
import { film, filmRest, isFilmed } from '../data/media'
import { clamp01, FILM_END, frameBox, frameTransform, ground, pace, Playhead, Reel, smooth } from '../lib/film'
import { useStillEdition } from '../lib/hooks'
import { formatPence } from '../lib/price'
import { bagActions, useFinish } from '../lib/store'
import { setTone } from '../lib/tone'
import { Arrow } from './Icons'
import { Swatches } from './Swatches'

const hero = getProduct(HERO_ID)
/** Loaded and decodable: a failed image also reports itself as complete. */
const usable = (img: HTMLImageElement) => img.complete && img.naturalWidth > 0


interface Props {
  onAdded: () => void
  /** False while another page is showing. */
  active: boolean
}

export function Stage(props: Props) {
  return useStillEdition() ? <StageStills {...props} /> : <StageFilm {...props} />
}

function Opening() {
  return (
    <>
      <h1 className="display-1">
        <span className="vh">ZS Leather Accessories. </span>Carry less.
        <br />
        Keep close.
      </h1>
      <div className="opening-actions">
        <a className="btn btn-light" href="#collection">
          Shop the collection
        </a>
        <a className="link" href={`#${hero.id}`}>
          {hero.name}, {formatPence(hero.pricePence)}
        </a>
      </div>
    </>
  )
}

interface BuyProps {
  onAdded: () => void
  group: string
  /** The film brings these two halves in one after the other. */
  swatchRef?: Ref<HTMLDivElement>
  footRef?: Ref<HTMLDivElement>
}
function Buy({ onAdded, group, swatchRef, footRef }: BuyProps) {
  const [finish, setFinish] = useFinish(hero.id)
  return (
    <>
      <div className="buy-swatches" ref={swatchRef}>
        <Swatches product={hero} value={finish.id} onChange={setFinish} group={group} names />
      </div>
      <div className="buy-foot" ref={footRef}>
        <h2 className="buy-name">
          <span>{hero.name}</span>
          <span className="num">{formatPence(hero.pricePence)}</span>
        </h2>
        <p className="muted">{hero.line}</p>
        <div className="buy-actions">
          <button
            className="btn btn-dark"
            type="button"
            onClick={() => {
              bagActions.add({ productId: hero.id, finishId: finish.id })
              onAdded()
            }}
          >
            Add to bag
          </button>
          <a className="link" href={`#${hero.id}`}>
            See it closely <Arrow />
          </a>
        </div>
      </div>
    </>
  )
}

/** The scroll film. Everything that moves is written straight to the DOM from one animation frame. */
function StageFilm({ onAdded, active }: Props) {
  const [finish] = useFinish(hero.id)
  const root = useRef<HTMLElement>(null)
  const pin = useRef<HTMLDivElement>(null)
  const frame = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const openImg = useRef<HTMLImageElement>(null)
  const closeImg = useRef<HTMLImageElement>(null)
  const thread = useRef<HTMLSpanElement>(null)
  const rule = useRef<HTMLSpanElement>(null)
  const openPart = useRef<HTMLDivElement>(null)
  const edgePart = useRef<HTMLParagraphElement>(null)
  const foldPart = useRef<HTMLParagraphElement>(null)
  const swatchPart = useRef<HTMLDivElement>(null)
  const footPart = useRef<HTMLDivElement>(null)
  const reel = useRef<Reel | null>(null)
  const p = useRef(0)
  const head = useRef(new Playhead())
  const wake = useRef<() => void>(() => {})
  const [cut, setCut] = useState(() => frameBox(innerWidth, innerHeight).cut)
  const [painted, setPainted] = useState(false)
  const [lit, setLit] = useState(true)

  // One loop: read scroll, ease towards it, write styles. It sleeps when nothing is moving.
  useLayoutEffect(() => {
    if (!active) return
    const el = root.current!
    let raf = 0
    let top = 0
    let run = 1
    let box = frameBox(innerWidth, innerHeight)
    let settled = false
    let past = false
    let before = performance.now()
    let arrived = Infinity // set by the first frame that is really shown, however long the page change took

    const measure = () => {
      const r = el.getBoundingClientRect()
      const pinH = pin.current!.offsetHeight
      top = r.top + scrollY
      run = Math.max(1, r.height - pinH)
      box = frameBox(pin.current!.offsetWidth, Math.max(pinH, innerHeight))
      Object.assign(frame.current!.style, { width: `${box.width}px`, height: `${box.height}px`, left: `${box.left}px`, top: `${box.top}px` })
      setCut(box.cut)
      settled = false
      kick()
    }

    const show = (part: RefObject<HTMLElement | null>, o: number, y = 0) => {
      const n = part.current
      if (!n) return
      n.style.opacity = o.toFixed(3)
      n.style.transform = y ? `translate3d(0,${y.toFixed(1)}px,0)` : 'none'
      n.style.pointerEvents = o > 0.6 ? 'auto' : 'none'
    }

    const paint = (x: number) => {
      el.style.backgroundColor = ground(x)
      frame.current!.style.transform = frameTransform(x, box)
      reel.current?.draw(x)
      // Sharp stills stand in at both ends when they have really arrived; the film covers for them until then.
      const hasFilm = !!canvas.current!.dataset.ready
      const opening = usable(openImg.current!) && (hasFilm ? x < 0.004 : x < 0.6 || !usable(closeImg.current!))
      const closing = !opening && usable(closeImg.current!) && (hasFilm ? x >= FILM_END - 0.001 : true)
      // With nothing ready to show, whatever is up stays up.
      if (opening || closing || hasFilm) {
        openImg.current!.style.visibility = opening ? 'visible' : 'hidden'
        closeImg.current!.style.visibility = closing ? 'visible' : 'hidden'
        canvas.current!.style.visibility = opening || closing ? 'hidden' : 'visible'
      }
      show(openPart, 1 - smooth(0.03, 0.11, x), -24 * smooth(0.02, 0.12, x))
      show(edgePart, smooth(0.2, 0.27, x) * (1 - smooth(0.4, 0.46, x)), 18 * (1 - smooth(0.2, 0.28, x)) - 18 * smooth(0.4, 0.46, x))
      show(foldPart, smooth(0.5, 0.56, x) * (1 - smooth(0.62, 0.67, x)), 18 * (1 - smooth(0.5, 0.57, x)) - 18 * smooth(0.62, 0.67, x))
      show(swatchPart, smooth(0.75, 0.82, x), 16 * (1 - smooth(0.75, 0.83, x)))
      show(footPart, smooth(0.82, 0.9, x), 16 * (1 - smooth(0.82, 0.9, x)))
      thread.current!.style.transform = `scaleX(${clamp01(x / 0.74).toFixed(4)})`
      thread.current!.style.opacity = (1 - smooth(0.74, 0.8, x)).toFixed(3)
      rule.current!.style.transform = `scaleX(${smooth(0.73, 0.85, x).toFixed(4)})`
      // Below the stage, other sections look after the header.
      const below = scrollY > top + run + 8
      if (!below || !past) setTone(below ? 'solid' : x > 0.66 ? 'light' : 'dark')
      past = below
      if (x > 0.01) setLit(false)
    }

    const tick = (now = performance.now()) => {
      raf = 0
      const dt = Math.min(64, Math.max(1, now - before))
      before = now
      const target = clamp01((scrollY - top) / run)
      // On arrival the page may still be moving to a remembered position: go straight there, without replaying the film.
      const away = scrollY < top - innerHeight || scrollY > top + run + innerHeight
      if (!settled || away || now - arrived < 300) head.current.jump(target)
      else head.current.follow(target, dt)
      settled = true
      p.current = pace(box.cut, head.current.at)
      paint(p.current)
      if (away) reel.current?.rest()
      if (head.current.at !== target) kick()
    }
    const kick = () => {
      if (raf) return
      if (performance.now() - before > 100) before = performance.now() - 16 // waking up: count one frame, not the pause
      raf = requestAnimationFrame((now) => {
        arrived = Math.min(arrived, now)
        tick(now)
      })
    }
    // The keyboard goes straight to the controls: they must not be focused and still hidden while the film plays.
    const focused = (e: FocusEvent) => {
      if (!(e.target as Element).matches(':focus-visible')) return
      settled = false
      kick()
    }

    wake.current = kick
    measure()
    tick()
    // Coming back, the page is put where it was just after this runs. Settle there before anything is drawn.
    let live = true
    queueMicrotask(() => {
      if (!live) return
      cancelAnimationFrame(raf)
      tick()
    })
    addEventListener('scroll', kick, { passive: true })
    el.addEventListener('focusin', focused)
    const ro = new ResizeObserver(measure)
    ro.observe(pin.current!)
    ro.observe(document.body)
    return () => {
      live = false
      cancelAnimationFrame(raf)
      removeEventListener('scroll', kick)
      el.removeEventListener('focusin', focused)
      ro.disconnect()
      wake.current = () => {}
      reel.current?.rest()
    }
  }, [active])

  // The reel for the current cut and finish. The previous picture stays up until the new one can paint.
  useEffect(() => {
    wake.current()
    const c = canvas.current!
    if (!isFilmed(finish.id)) {
      // The last film frame covers until this finish's own picture has arrived.
      const img = closeImg.current!
      const drop = () => {
        delete c.dataset.ready
        wake.current()
      }
      if (usable(img)) drop()
      else img.addEventListener('load', drop, { once: true })
      return () => img.removeEventListener('load', drop)
    }
    let stopped = false
    let made: Reel | null = null
    const begin = () => {
      if (stopped) return
      made = new Reel(c, cut, finish.id, p.current, () => {
        c.dataset.ready = finish.id
        setPainted(true)
        wake.current()
      })
      reel.current = made
    }
    // Let the opening picture and the type arrive first.
    const t = setTimeout(begin, document.readyState === 'complete' ? 0 : 350)
    return () => {
      stopped = true
      clearTimeout(t)
      made?.stop()
      if (reel.current === made) reel.current = null
    }
  }, [cut, finish.id])

  // Keyboard focus inside a hidden part of the stage brings that part into view.
  const goTo = (end: boolean) => {
    if (end ? p.current > 0.88 : p.current < 0.03) return
    const el = root.current!
    scrollTo({ top: el.offsetTop + (end ? el.offsetHeight - pin.current!.offsetHeight : 0), behavior: 'instant' })
  }

  return (
    <section className="stage" ref={root} aria-label={`${hero.name}, shown in motion`} data-painted={painted || undefined}>
      <div className="stage-pin" ref={pin}>
        <div className="film" ref={frame}>
          <img ref={openImg} src={filmRest(cut, finish.id, 'open')} width={film[cut].width} height={film[cut].height} alt={altText(hero, finish, 'main')} fetchPriority="high" onLoad={() => wake.current()} />
          <canvas ref={canvas} aria-hidden="true" />
          <img ref={closeImg} src={filmRest(cut, finish.id, 'close')} width={film[cut].width} height={film[cut].height} alt="" style={{ visibility: 'hidden' }} onLoad={() => wake.current()} />
          {lit && <EdgeLight cut={cut} />}
        </div>
        <div className="stage-copy">
          <span className="thread" ref={thread} aria-hidden="true" />
          <div className="part part-open" ref={openPart} onFocus={() => goTo(false)}>
            <Opening />
          </div>
          <p className="part part-line display-2" ref={edgePart}>
            Follow the edge.
          </p>
          <p className="part part-line display-2" ref={foldPart}>
            Four cards. One fold.
          </p>
          <div className="part part-buy" onFocus={() => goTo(true)}>
            <span className="buy-rule" ref={rule} aria-hidden="true" />
            <div className="buy">
              <Buy onAdded={onAdded} group="stage" swatchRef={swatchPart} footRef={footPart} />
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}

/** One warm light runs along the cardholder's painted edge, once, as the page opens. */
function EdgeLight({ cut }: { cut: 'wide' | 'tall' }) {
  return (
    <svg className="edge-light" viewBox={cut === 'wide' ? '0 0 1280 720' : '0 0 640 1138'} aria-hidden="true">
      <path pathLength={100} d={EDGE[cut]} />
    </svg>
  )
}
/** Projected from the 3D model by studio/measure.py, at 1280 x 720 and 640 x 1138. */
const EDGE = {
  wide: 'M590.5 580.5L586.4 551.1L582.3 521.7L578.1 492.1L574 462.4L569.8 432.5L565.6 402.6L561.4 372.5L557.2 342.3L553 312L548.7 281.6L544.4 251.1L544.3 241.8L546.7 232.8L551.2 224.6L557.6 217.8L565.6 212.9L574.4 210.3L617.6 203.3L702.9 189.4L787.1 175.7L870 162.2L951.7 149L1032.3 135.9L1040.8 135.7L1048.9 137.8L1056.1 142.1L1061.9 148.3L1065.9 155.9L1067.9 164.4L1070.5 189.1L1075.6 238.4L1080.8 287.3L1085.8 335.9',
  tall: 'M87 591.5L83.4 566.2L79.7 540.7L76 515.1L72.3 489.4L68.6 463.6L64.9 437.7L61.1 411.6L57.4 385.5L53.6 359.2L49.8 332.8L46 306.2L45.9 298.2L47.9 290.3L51.8 283.1L57.4 277.2L64.4 272.8L72.1 270.4L109.8 263.9L184.6 251L258.2 238.3L330.9 225.7L402.5 213.3L473.2 201.1L480.6 200.9L487.7 202.7L494 206.3L499.1 211.6L502.6 218.2L504.3 225.7L508.8 268.7L513.2 311.4L519.7 374.9',
} as const

/** The same story, words and controls as four still pictures, with nothing pinned and nothing moving. */
function StageStills({ onAdded, active }: Props) {
  const [finish] = useFinish(hero.id)
  const dark = useRef<HTMLDivElement>(null)
  const [cut, setCut] = useState(() => frameBox(innerWidth, innerHeight).cut)
  useEffect(() => {
    if (!active) return
    let past = false
    const update = () => {
      const below = dark.current!.getBoundingClientRect().bottom <= 40
      if (!below || !past) setTone(below ? 'solid' : 'dark')
      past = below
      setCut(frameBox(innerWidth, innerHeight).cut)
    }
    update()
    addEventListener('scroll', update, { passive: true })
    addEventListener('resize', update)
    return () => {
      removeEventListener('scroll', update)
      removeEventListener('resize', update)
    }
  }, [active])
  const { width, height } = film[cut]
  return (
    <section className="stills" data-cut={cut} aria-label={hero.name}>
      <div ref={dark} className="stills-dark">
        <div className="still-panel">
          <img width={width} height={height} src={filmRest(cut, finish.id, 'open')} alt={altText(hero, finish, 'main')} />
          <div className="still-copy">
            <Opening />
          </div>
        </div>
        <div className="still-panel">
          <img width={width} height={height} src={filmRest(cut, finish.id, 'edge')} alt={altText(hero, finish, 'detail')} />
          <p className="still-copy display-2">Follow the edge.</p>
        </div>
        <div className="still-panel">
          <img width={width} height={height} src={filmRest(cut, finish.id, 'fold')} alt={altText(hero, finish, 'alt')} />
          <p className="still-copy display-2">Four cards. One fold.</p>
        </div>
      </div>
      <div className="still-panel still-light">
        <img width={width} height={height} src={filmRest(cut, finish.id, 'close')} alt="" />
        <div className="still-copy buy">
          <Buy onAdded={onAdded} group="stills" />
        </div>
      </div>
    </section>
  )
}

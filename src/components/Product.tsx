import { useEffect, useId, useRef, useState } from 'react'
import { altText, getProduct, NOTICE, type Finish, type Product as ProductType, type ShotId } from '../data/catalogue'
import { still, stillSet } from '../data/media'
import { formatPence } from '../lib/price'
import { bagActions, useFinish } from '../lib/store'
import { Arrow } from './Icons'
import { SizeDrawing } from './SizeDrawing'
import { Swatches } from './Swatches'

const SHOTS: readonly ShotId[] = ['main', 'alt', 'detail']

export function Product({ product, onAdded }: { product: ProductType; onAdded: () => void }) {
  const [finish, setFinish] = useFinish(product.id)
  const [size, setSize] = useState<string>()
  const [needsSize, setNeedsSize] = useState(false)
  const [mainButtonSeen, setMainButtonSeen] = useState(true)
  const button = useRef<HTMLButtonElement>(null)
  const sizeBox = useRef<HTMLFieldSetElement>(null)

  // The bar at the foot of a phone screen steps in only while the main button is out of view.
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setMainButtonSeen(e!.isIntersecting), { rootMargin: '-64px 0px 0px 0px' })
    io.observe(button.current!)
    return () => io.disconnect()
  }, [])

  const add = () => {
    if (product.sizes && !size) {
      setNeedsSize(true)
      sizeBox.current!.scrollIntoView({ block: 'center', behavior: 'instant' })
      sizeBox.current!.querySelector('input')!.focus({ preventScroll: true })
      return
    }
    bagActions.add({ productId: product.id, finishId: finish.id, ...(size ? { size } : {}) })
    onAdded()
  }

  return (
    <article className="product" aria-labelledby="page-title">
      <a className="link product-back" href="#collection">
        <Arrow back /> The collection
      </a>
      <Gallery product={product} finish={finish} />
      <div className="product-info">
        <div className="product-head">
          <h1 className="display-2" id="page-title" tabIndex={-1}>
            {product.name}
          </h1>
          <p className="product-price num">{formatPence(product.pricePence)}</p>
        </div>
        <p className="lede">{product.description}</p>
        <Swatches product={product} value={finish.id} onChange={setFinish} group="page" names />
        {product.sizes && (
          <SizePicker
            sizes={product.sizes}
            value={size}
            error={needsSize && !size}
            boxRef={sizeBox}
            onChange={(s) => {
              setSize(s)
              setNeedsSize(false)
            }}
          />
        )}
        <button ref={button} className="btn btn-dark btn-wide" type="button" onClick={add}>
          Add to bag
        </button>
        <p className="notice">{NOTICE}</p>
        <section className="spec" aria-label="Details">
          <ul className="spec-list">
            {product.details.map((d) => (
              <li key={d}>{d}</li>
            ))}
          </ul>
        </section>
        <section className="spec" aria-labelledby="size-title">
          <h2 className="display-4" id="size-title">
            Beside a bank card
          </h2>
          <SizeDrawing product={product} />
          <dl className="dims">
            {product.dimensions.map((d) => (
              <div key={d.label}>
                <dt>{d.label}</dt>
                <dd className="num">{d.value}</dd>
              </div>
            ))}
          </dl>
        </section>
      </div>
      <Pairs ids={product.pairsWith} />
      <div className="buybar" data-show={!mainButtonSeen || undefined} inert={mainButtonSeen}>
        <span className="buybar-name">
          <span>{product.name}</span>
          <span className="muted">
            {finish.name}
            {size && `, ${size} ${product.sizes!.unit}`}
          </span>
        </span>
        <button className="btn btn-dark" type="button" onClick={add}>
          Add <span className="num">{formatPence(product.pricePence)}</span>
          <span className="vh"> to bag</span>
        </button>
      </div>
    </article>
  )
}

interface SizePickerProps {
  sizes: NonNullable<ProductType['sizes']>
  value: string | undefined
  error: boolean
  boxRef: React.RefObject<HTMLFieldSetElement | null>
  onChange: (s: string) => void
}
function SizePicker({ sizes, value, error, boxRef, onChange }: SizePickerProps) {
  const hint = useId()
  return (
    <fieldset className="sizes" ref={boxRef} aria-describedby={hint} data-error={error || undefined}>
      <legend>
        {sizes.label} <span className="muted">({sizes.unit})</span>
      </legend>
      <div className="sizes-row">
        {sizes.options.map((s) => (
          <label key={s} className="size">
            <input className="vh" type="radio" name="size" value={s} checked={value === s} onChange={() => onChange(s)} />
            <span className="num">{s}</span>
          </label>
        ))}
      </div>
      <p id={hint} className={error ? 'sizes-error' : 'muted'} role={error ? 'alert' : undefined}>
        {error ? 'Choose a waist size before adding this to your bag.' : sizes.hint}
      </p>
    </fieldset>
  )
}

/** A native scroll-snap strip, so swiping feels like the phone's own; the buttons and thumbnails drive the same strip. */
function Gallery({ product, finish }: { product: ProductType; finish: Finish }) {
  const strip = useRef<HTMLUListElement>(null)
  const [at, setAt] = useState(0)
  const go = (i: number) => {
    const s = strip.current!
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
    s.scrollTo({ left: s.clientWidth * i, behavior: calm ? 'instant' : 'smooth' })
  }
  return (
    <section className="gallery" aria-label={`${product.name} pictures`}>
      <ul className="gallery-strip" ref={strip} tabIndex={0} aria-label="Pictures, scroll sideways" onScroll={(e) => setAt(Math.round(e.currentTarget.scrollLeft / Math.max(1, e.currentTarget.clientWidth)))}>
        {SHOTS.map((shot, i) => (
          <li key={shot} data-shot={shot}>
            <img
              src={still(product.id, finish.id, shot, 1100)}
              srcSet={stillSet(product.id, finish.id, shot)}
              sizes="(min-width: 1000px) 58vw, 100vw"
              width="1100"
              height="1100"
              fetchPriority={i === 0 ? 'high' : 'auto'}
              decoding={i === 0 ? 'sync' : 'async'}
              alt={altText(product, finish, shot)}
            />
          </li>
        ))}
      </ul>
      <div className="gallery-bar">
        <div className="thumbs" role="group" aria-label="Choose a picture">
          {SHOTS.map((shot, i) => (
            <button key={shot} type="button" className="thumb" aria-current={at === i || undefined} onClick={() => go(i)}>
              <img src={still(product.id, finish.id, shot, 560)} width="560" height="560" alt="" decoding="async" />
              <span>{product.shots[shot].label}</span>
            </button>
          ))}
        </div>
        <div className="steps">
          <button type="button" className="step" onClick={() => go(at - 1)} disabled={at === 0} aria-label="Previous picture">
            <Arrow back />
          </button>
          <button type="button" className="step" onClick={() => go(at + 1)} disabled={at === SHOTS.length - 1} aria-label="Next picture">
            <Arrow />
          </button>
        </div>
      </div>
    </section>
  )
}

function Pairs({ ids }: { ids: readonly string[] }) {
  return (
    <section className="pairs" aria-labelledby="pairs-title">
      <h2 className="display-3" id="pairs-title">
        Goes with
      </h2>
      <ul>
        {ids.map((id) => (
          <Pair key={id} product={getProduct(id)} />
        ))}
      </ul>
    </section>
  )
}
function Pair({ product }: { product: ProductType }) {
  const [finish] = useFinish(product.id)
  return (
    <li>
      <a className="tile-link" href={`#${product.id}`}>
        <span className="tile-picture">
          <img src={still(product.id, finish.id, 'main', 560)} width="560" height="560" loading="lazy" decoding="async" alt={altText(product, finish, 'main')} />
        </span>
        <span className="tile-title">
          <span className="tile-name">{product.name}</span>
          <span className="num">{formatPence(product.pricePence)}</span>
        </span>
      </a>
    </li>
  )
}

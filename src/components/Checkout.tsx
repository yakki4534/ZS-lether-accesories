import { useState } from 'react'
import { getFinish, getProduct, NOTICE } from '../data/catalogue'
import { still } from '../data/media'
import { lineKey, linePence, subtotalPence, type Bag } from '../lib/bag'
import { formatPence } from '../lib/price'
import { bagActions, useBag } from '../lib/store'
import { Arrow } from './Icons'

/**
 * Demo checkout. It asks for nothing, sends nothing and charges nothing: the
 * button clears the bag and shows a closing message. A real checkout would
 * replace this file alone.
 */
export function Checkout({ onBag }: { onBag: () => void }) {
  const bag = useBag()
  const [done, setDone] = useState<Bag>()
  if (done)
    return (
      <section className="checkout checkout-done" aria-labelledby="page-title">
        <h1 className="display-2" id="page-title" tabIndex={-1} ref={(n) => n?.focus({ preventScroll: true })}>
          That’s the whole demo.
        </h1>
        <p className="lede">No order was placed, nothing was charged and no details were taken. Your demo bag, which came to {formatPence(subtotalPence(done))}, is now empty.</p>
        <a className="btn btn-dark" href="#collection">
          Back to the collection
        </a>
      </section>
    )
  if (bag.length === 0)
    return (
      <section className="checkout" aria-labelledby="page-title">
        <h1 className="display-2" id="page-title" tabIndex={-1}>
          Your bag is empty.
        </h1>
        <p className="lede">Add something first and it will be listed here.</p>
        <a className="btn btn-dark" href="#collection">
          Shop the collection
        </a>
      </section>
    )
  return (
    <section className="checkout" aria-labelledby="page-title">
      <a className="link product-back" href="#collection">
        <Arrow back /> The collection
      </a>
      <h1 className="display-2" id="page-title" tabIndex={-1}>
        Demo checkout
      </h1>
      <p className="lede">This is where payment and delivery would go. In this preview there is nothing to fill in, and no order will be placed.</p>
      <ul className="summary">
        {bag.map((l) => {
          const p = getProduct(l.productId)
          const f = getFinish(p, l.finishId)
          return (
            <li key={lineKey(l)}>
              <img src={still(p.id, f.id, 'main', 560)} width="560" height="560" alt="" />
              <span className="summary-text">
                <span>
                  {p.name} <span className="num muted">× {l.qty}</span>
                </span>
                <span className="muted">
                  {f.name}
                  {l.size && `, ${l.size} ${p.sizes!.unit}`}
                </span>
              </span>
              <span className="num">{formatPence(linePence(l))}</span>
            </li>
          )
        })}
      </ul>
      <p className="bag-total">
        <span>Total</span>
        <span className="num">{formatPence(subtotalPence(bag))}</span>
      </p>
      <div className="checkout-actions">
        <button
          className="btn btn-dark"
          type="button"
          onClick={() => {
            setDone(bag)
            bagActions.clear()
            scrollTo({ top: 0, behavior: 'instant' })
          }}
        >
          Complete demo
        </button>
        <button className="link" type="button" onClick={onBag}>
          Change the bag
        </button>
      </div>
      <p className="notice">{NOTICE}</p>
    </section>
  )
}

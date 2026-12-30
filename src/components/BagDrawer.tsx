import { useEffect, useRef } from 'react'
import { getFinish, getProduct, NOTICE } from '../data/catalogue'
import { still } from '../data/media'
import { lineKey, linePence, MAX_QTY, subtotalPence, type BagLine } from '../lib/bag'
import { formatPence } from '../lib/price'
import { bagActions, useBag } from '../lib/store'
import { Close, Minus, Plus } from './Icons'

/** A native modal dialog: focus is held inside, Escape closes it, and focus returns to where it was. */
export function BagDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const title = useRef<HTMLHeadingElement>(null)
  const bag = useBag()

  useEffect(() => {
    const d = dialog.current!
    if (open && !d.open) {
      d.showModal()
      title.current!.focus({ preventScroll: true })
      document.documentElement.classList.add('locked')
    }
    if (!open && d.open) d.close()
    if (!open) document.documentElement.classList.remove('locked')
  }, [open])

  return (
    <dialog ref={dialog} className="bag" aria-labelledby="bag-title" onClose={onClose} onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="bag-inner">
        <div className="bag-head">
          <h2 className="display-3" id="bag-title" ref={title} tabIndex={-1}>
            Your bag
          </h2>
          <button className="step" type="button" onClick={onClose} aria-label="Close bag">
            <Close />
          </button>
        </div>
        {bag.length === 0 ? (
          <div className="bag-empty">
            <p className="lede">Nothing in here yet.</p>
            <a className="btn btn-dark" href="#collection" onClick={onClose}>
              Shop the collection
            </a>
          </div>
        ) : (
          <>
            <ul className="bag-lines">
              {bag.map((l) => (
                <Line key={lineKey(l)} line={l} onOpen={onClose} onEmptied={() => title.current?.focus({ preventScroll: true })} />
              ))}
            </ul>
            <div className="bag-foot">
              <p className="bag-total" role="status">
                <span>Subtotal</span>
                <span className="num">{formatPence(subtotalPence(bag))}</span>
              </p>
              <a className="btn btn-dark btn-wide" href="#checkout" onClick={onClose}>
                Go to demo checkout
              </a>
              <button className="link" type="button" onClick={onClose}>
                Keep looking
              </button>
              <p className="notice">{NOTICE}</p>
            </div>
          </>
        )}
      </div>
    </dialog>
  )
}

function Line({ line, onOpen, onEmptied }: { line: BagLine; onOpen: () => void; onEmptied: () => void }) {
  const p = getProduct(line.productId)
  const f = getFinish(p, line.finishId)
  const key = lineKey(line)
  const what = `${p.name}, ${f.name}${line.size ? `, ${line.size} ${p.sizes!.unit}` : ''}`
  return (
    <li className="line" data-line={key}>
      <a className="line-picture" href={`#${p.id}`} onClick={onOpen} tabIndex={-1} aria-hidden="true">
        <img src={still(p.id, f.id, 'main', 560)} width="560" height="560" alt="" />
      </a>
      <div className="line-text">
        <a className="line-name" href={`#${p.id}`} onClick={onOpen}>
          {p.name}
        </a>
        <span className="num line-price">{formatPence(linePence(line))}</span>
        <span className="muted line-variant">
          {f.name}
          {line.size && `, ${line.size} ${p.sizes!.unit}`}
        </span>
      </div>
      <div className="line-tools">
        <div className="qty" role="group" aria-label={`Quantity of ${what}`}>
          <button type="button" className="step" onClick={() => bagActions.setQty(key, line.qty - 1)} disabled={line.qty <= 1} aria-label="One fewer">
            <Minus />
          </button>
          <span className="num" aria-live="polite">
            {line.qty}
          </span>
          <button type="button" className="step" onClick={() => bagActions.setQty(key, line.qty + 1)} disabled={line.qty >= MAX_QTY} aria-label="One more">
            <Plus />
          </button>
        </div>
        <button
          type="button"
          className="link"
          onClick={() => {
            bagActions.remove(key)
            onEmptied()
          }}
          aria-label={`Remove ${what}`}
        >
          Remove
        </button>
      </div>
    </li>
  )
}

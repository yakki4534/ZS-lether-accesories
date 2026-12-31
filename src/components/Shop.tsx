import { useId, useLayoutEffect, useRef, useState } from 'react'
import { altText, categories, leathers, NOTICE, products, type LeatherId, type Product } from '../data/catalogue'
import { chip, still, stillSet } from '../data/media'
import { formatPence } from '../lib/price'
import { kindHash, kindName, type Kind } from '../lib/route'
import { finishActions, useFinish } from '../lib/store'
import { soften } from '../lib/transition'
import { Arrow } from './Icons'
import { Photo } from './Photo'
import { Swatches } from './Swatches'

const inLeather = (p: Product, leather: LeatherId) => p.finishes.find((f) => f.leathers.includes(leather))

/** One group of pieces on a page of its own, or every group in turn. */
export function Shop({ kind }: { kind: Kind }) {
  const [chosen, setChosen] = useState<LeatherId | null>(null)
  const shelves = useRef<HTMLDivElement>(null)
  const kinds = useRef<HTMLElement>(null)
  const every = kind === 'all'
  const here = products.filter((p) => every || p.category === kind)
  // Only the colours these pieces come in. A colour chosen in another group stays chosen if it can.
  const used = (Object.keys(leathers) as LeatherId[]).filter((l) => here.some((p) => inLeather(p, l)))
  const leather = chosen && used.includes(chosen) ? chosen : null
  const groups = categories
    .map((c) => ({ ...c, pieces: here.filter((p) => p.category === c.id && (!leather || inLeather(p, leather))) }))
    .filter((g) => g.pieces.length > 0)
  const count = groups.reduce((n, g) => n + g.pieces.length, 0)

  const chooseLeather = (next: LeatherId | null) =>
    soften(
      () => {
        setChosen(next)
        // Every piece that comes in the chosen leather is shown in it, here and on its own page.
        if (next) finishActions.setMany(products.flatMap((p) => (inLeather(p, next) ? [[p.id, inLeather(p, next)!.id] as const] : [])))
      },
      () => shelves.current,
    )

  // On a narrow screen the row of groups runs off the side: bring the open one into view.
  useLayoutEffect(() => {
    const row = kinds.current!
    const open = row.querySelector<HTMLElement>('[aria-current]')!
    row.scrollLeft = open.offsetLeft - (row.clientWidth - open.offsetWidth) / 2
  }, [kind])

  return (
    <section className="shop" aria-labelledby="shop-title">
      <a className="link product-back" href="#collection">
        <Arrow back /> The collection
      </a>
      <div className="collection-head">
        <div>
          <h1 className="display-2" id="shop-title" tabIndex={-1}>
            {kindName(kind)}
          </h1>
          <p className="shop-line">{categories.find((c) => c.id === kind)?.line ?? 'Every piece in the collection, group by group.'}</p>
        </div>
        <p className="notice">{NOTICE}</p>
      </div>
      <div className="filters">
        <nav className="filters-kind" aria-label="Groups" ref={kinds}>
          {[...categories.map((c) => c.id), 'all' as const].map((k) => (
            <a key={k} className="filter" href={kindHash(k)} aria-current={k === kind ? 'page' : undefined}>
              <span>{kindName(k)}</span>
            </a>
          ))}
        </nav>
        <LeatherFilter used={used} value={leather} onChange={chooseLeather} />
      </div>
      <p className="filter-count num" role="status">
        {count} {count === 1 ? 'piece' : 'pieces'}
        {leather && ` in ${leathers[leather]}`}
      </p>
      <div className="groups" ref={shelves}>
        {groups.map((g) => (
          <section key={g.id} className="group" aria-labelledby={every ? `group-${g.id}` : 'shop-title'}>
            {every && (
              <div className="group-head">
                <h2 className="display-3" id={`group-${g.id}`}>
                  {g.name}
                </h2>
                <p className="muted">{g.line}</p>
              </div>
            )}
            <ul className="grid" data-count={Math.min(5, g.pieces.length)}>
              {g.pieces.map((p, i) => (
                <Tile key={p.id} product={p} large={i === 0 && (g.pieces.length >= 5 || g.pieces.length === 3)} />
              ))}
            </ul>
          </section>
        ))}
      </div>
    </section>
  )
}

/** Shows the page in one leather. */
function LeatherFilter({ used, value, onChange }: { used: readonly LeatherId[]; value: LeatherId | null; onChange: (l: LeatherId | null) => void }) {
  const name = useId()
  return (
    <fieldset className="leathers">
      <legend className="vh">Show in one colour</legend>
      <label className="leather-any">
        <input className="vh" type="radio" name={name} checked={value === null} onChange={() => onChange(null)} />
        <span>Every colour</span>
      </label>
      {used.map((l) => (
        <label key={l} className="swatch">
          <input className="vh" type="radio" name={name} checked={value === l} onChange={() => onChange(l)} />
          <span className="chip" aria-hidden="true">
            <img src={chip(l)} width="160" height="160" alt="" loading="lazy" />
          </span>
          <span className="vh">{leathers[l]}</span>
        </label>
      ))}
    </fieldset>
  )
}

function Tile({ product, large }: { product: Product; large: boolean }) {
  const [finish, setFinish] = useFinish(product.id)
  const [turned, setTurned] = useState(false)
  const sizes = large ? '(min-width: 1000px) 48vw, 100vw' : '(min-width: 1000px) 24vw, (max-width: 480px) 180px, 48vw'
  return (
    <li className={large ? 'tile tile-large' : 'tile'}>
      <a
        className="tile-link"
        href={`#${product.id}`}
        data-product={product.id}
        onPointerEnter={(e) => e.pointerType === 'mouse' && setTurned(true)}
      >
        <span className="tile-picture">
          <Photo src={still(product.id, finish.id, 'main', 560)} srcSet={stillSet(product.id, finish.id, 'main')} sizes={sizes} alt={altText(product, finish, 'main')} />
          {turned && <img className="tile-second" src={still(product.id, finish.id, 'alt', 560)} srcSet={stillSet(product.id, finish.id, 'alt')} sizes={sizes} width="1100" height="1100" decoding="async" alt="" />}
        </span>
        <span className="tile-title">
          <span className="tile-name">{product.name}</span>
          <span className="num">{formatPence(product.pricePence)}</span>
        </span>
      </a>
      <div className="tile-foot">
        <span className="muted tile-finish" aria-hidden="true">
          {finish.name}
        </span>
        <Swatches product={product} value={finish.id} onChange={setFinish} group="tile" />
      </div>
    </li>
  )
}

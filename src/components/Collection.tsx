import { useId, useState } from 'react'
import { altText, categories, leathers, NOTICE, products, type LeatherId, type Product } from '../data/catalogue'
import { chip, still, stillSet } from '../data/media'
import { formatPence } from '../lib/price'
import { dissolve } from '../lib/transition'
import { filterActions, finishActions, useFilter, useFinish } from '../lib/store'
import { Photo } from './Photo'
import { Swatches } from './Swatches'

const inLeather = (p: Product, leather: LeatherId) => p.finishes.find((f) => f.leathers.includes(leather))

export function Collection() {
  const filter = useFilter()
  const [leather, setLeather] = useState<LeatherId | null>(null)
  const groups = categories
    .filter((c) => filter === 'all' || c.id === filter)
    .map((c) => ({ ...c, pieces: products.filter((p) => p.category === c.id && (!leather || inLeather(p, leather))) }))
    .filter((g) => g.pieces.length > 0)
  const count = groups.reduce((n, g) => n + g.pieces.length, 0)

  const chooseLeather = (next: LeatherId | null) =>
    dissolve(() => {
      setLeather(next)
      // Every piece that comes in the chosen leather is shown in it, here and on its own page.
      if (next) finishActions.setMany(products.flatMap((p) => (inLeather(p, next) ? [[p.id, inLeather(p, next)!.id] as const] : [])))
    })

  return (
    <section className="collection" id="collection" aria-labelledby="collection-title" tabIndex={-1}>
      <div className="collection-head">
        <h2 className="display-2" id="collection-title">
          The collection
        </h2>
        <p className="notice">{NOTICE}</p>
      </div>
      <div className="filters">
        <div className="filters-kind" role="group" aria-label="Show">
          {[{ id: 'all' as const, name: 'All' }, ...categories].map((c) => (
            <button key={c.id} type="button" className="filter" aria-pressed={filter === c.id} onClick={() => dissolve(() => filterActions.set(c.id))}>
              <span>{c.name}</span>
            </button>
          ))}
        </div>
        <LeatherFilter value={leather} onChange={chooseLeather} />
      </div>
      <p className="filter-count num" role="status">
        {count} {count === 1 ? 'piece' : 'pieces'}
        {leather && ` in ${leathers[leather]}`}
      </p>
      <div className="groups">
        {groups.map((g) => (
          <section key={g.id} className="group" aria-labelledby={`group-${g.id}`}>
            <div className="group-head">
              <h3 className="display-3" id={`group-${g.id}`}>
                {g.name}
              </h3>
              <p className="muted">{g.line}</p>
            </div>
            <ul className="grid" data-pair={(g.pieces.length >= 5 && g.pieces.length % 4 === 3) || undefined}>
              {g.pieces.map((p, i) => (
                <Tile key={p.id} product={p} large={i === 0 && g.pieces.length >= 5} />
              ))}
            </ul>
          </section>
        ))}
        {count === 0 && (
          <p className="lede">
            Nothing here comes in {leather && leathers[leather]}.{' '}
            <button type="button" className="link" onClick={() => chooseLeather(null)}>
              Show every colour
            </button>
          </p>
        )}
      </div>
    </section>
  )
}

/** Shows the whole collection in one leather. */
function LeatherFilter({ value, onChange }: { value: LeatherId | null; onChange: (l: LeatherId | null) => void }) {
  const name = useId()
  const used = (Object.keys(leathers) as LeatherId[]).filter((l) => products.some((p) => inLeather(p, l)))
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

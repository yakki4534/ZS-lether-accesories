import { useState } from 'react'
import { altText, categories, NOTICE, products, type CategoryId, type Product } from '../data/catalogue'
import { still, stillSet } from '../data/media'
import { formatPence } from '../lib/price'
import { useFinish } from '../lib/store'
import { Swatches } from './Swatches'

type Filter = CategoryId | 'all'
/** Pieces given extra room in the full collection. */
const SPAN: Record<string, string> = { weekender: 'tile-large', 'travel-wash-bag': 'tile-wide' }

export function Collection() {
  const [filter, setFilter] = useState<Filter>('all')
  const shown = filter === 'all' ? products : products.filter((p) => p.category === filter)
  // The Weekender breaks the rhythm early in the full view; filtered views keep catalogue order.
  const ordered = filter === 'all' ? arrange(shown) : shown
  return (
    <section className="collection" id="collection" aria-labelledby="collection-title" tabIndex={-1}>
      <div className="collection-head">
        <h2 className="display-2" id="collection-title">
          The collection
        </h2>
        <p className="notice">{NOTICE}</p>
      </div>
      <div className="filters" role="group" aria-label="Filter the collection">
        {[{ id: 'all' as const, name: 'All' }, ...categories].map((c) => (
          <button key={c.id} type="button" className="filter" aria-pressed={filter === c.id} onClick={() => setFilter(c.id)}>
            <span>{c.name}</span>
          </button>
        ))}
        <p className="filter-count num" role="status">
          {shown.length} pieces
        </p>
      </div>
      <ul className="grid" data-filtered={filter !== 'all' || undefined}>
        {ordered.map((p) => (
          <Tile key={p.id} product={p} className={filter === 'all' ? SPAN[p.id] : undefined} />
        ))}
      </ul>
    </section>
  )
}

function arrange(list: readonly Product[]): Product[] {
  const rest = list.filter((p) => p.id !== 'weekender')
  const big = list.filter((p) => p.id === 'weekender')
  const last = rest.filter((p) => p.id === 'travel-wash-bag')
  const small = rest.filter((p) => p.id !== 'travel-wash-bag')
  return [...small.slice(0, 2), ...big, ...small.slice(2), ...last]
}

function Tile({ product, className = '' }: { product: Product; className?: string | undefined }) {
  const [finish, setFinish] = useFinish(product.id)
  const [turned, setTurned] = useState(false)
  const sizes = className ? '(min-width: 1000px) 48vw, 100vw' : '(min-width: 1000px) 24vw, 48vw'
  return (
    <li className={`tile ${className}`}>
      <a
        className="tile-link"
        href={`#${product.id}`}
        data-product={product.id}
        onPointerEnter={(e) => e.pointerType === 'mouse' && setTurned(true)}
      >
        <span className="tile-picture">
          <img src={still(product.id, finish.id, 'main', 560)} srcSet={stillSet(product.id, finish.id, 'main')} sizes={sizes} width="1100" height="1100" loading="lazy" decoding="async" alt={altText(product, finish, 'main')} />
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

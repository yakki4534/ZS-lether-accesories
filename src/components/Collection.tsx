import { altText, categories, getFinish, getProduct, NOTICE, products } from '../data/catalogue'
import { still, stillSet } from '../data/media'
import { kindHash } from '../lib/route'
import { Arrow } from './Icons'
import { Photo } from './Photo'

/** The way into the shop: one box for each kind of piece, each leading to a page of its own. */
export function Collection() {
  return (
    <section className="collection" id="collection" aria-labelledby="collection-title" tabIndex={-1}>
      <div className="collection-head">
        <h2 className="display-2" id="collection-title">
          The collection
        </h2>
        <p className="notice">{NOTICE}</p>
      </div>
      <ul className="boxes">
        {categories.map((c) => {
          const cover = getProduct(c.cover.product)
          const finish = getFinish(cover, c.cover.finish)
          const count = products.filter((p) => p.category === c.id).length
          return (
            <li key={c.id}>
              <a className="box" href={kindHash(c.id)}>
                <span className="box-picture">
                  <Photo
                    src={still(cover.id, finish.id, 'main', 560)}
                    srcSet={stillSet(cover.id, finish.id, 'main')}
                    sizes="(min-width: 1000px) 24vw, (max-width: 480px) 170px, 40vw"
                    alt={altText(cover, finish, 'main')}
                  />
                </span>
                <span className="box-words">
                  <span className="box-name">{c.name}</span>
                  <span className="box-count num">{count} pieces</span>
                </span>
              </a>
            </li>
          )
        })}
      </ul>
      <a className="link boxes-all" href={kindHash('all')}>
        See all {products.length} pieces <Arrow />
      </a>
    </section>
  )
}

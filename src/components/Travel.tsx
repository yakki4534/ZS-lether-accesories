import { getProduct } from '../data/catalogue'
import { travelScene } from '../data/media'
import { formatPence } from '../lib/price'
import { Arrow } from './Icons'

const pieces = [getProduct('weekender'), getProduct('passport-cover')]

export function Travel() {
  return (
    <section className="travel" aria-labelledby="travel-title">
      <div className="travel-copy">
        <h2 className="display-2" id="travel-title">
          Going somewhere?
        </h2>
        <p className="lede">One holds the weekend. The other gets you through the gate. Shown together at their true sizes.</p>
        <ul className="travel-links">
          {pieces.map((p) => (
            <li key={p.id}>
              <a href={`#${p.id}`}>
                <span>{p.name}</span>
                <span className="num">{formatPence(p.pricePence)}</span>
                <Arrow />
              </a>
            </li>
          ))}
        </ul>
      </div>
      <picture>
        <source media="(min-width: 760px)" srcSet={travelScene('wide')} width="1800" height="1012" />
        <img src={travelScene('tall')} width="1000" height="1250" loading="lazy" decoding="async" alt="The Cognac Weekender holdall with a Forest Passport Cover standing in front of it, far smaller" />
      </picture>
    </section>
  )
}

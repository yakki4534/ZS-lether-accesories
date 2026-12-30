import { products } from '../data/catalogue'
import { Mark } from './Icons'

export function Footer({ onBag }: { onBag: () => void }) {
  return (
    <footer className="footer">
      <div className="footer-brand">
        <Mark className="footer-mark" />
        <p className="display-3">
          Crafted for style.
          <br />
          Made to last.
        </p>
      </div>
      <nav className="footer-nav" aria-label="All pieces">
        <ul>
          {products.map((p) => (
            <li key={p.id}>
              <a href={`#${p.id}`}>{p.name}</a>
            </li>
          ))}
        </ul>
        <ul>
          <li>
            <a href="#collection">The collection</a>
          </li>
          <li>
            <button type="button" onClick={onBag} aria-haspopup="dialog">
              Your bag
            </button>
          </li>
          <li>
            <a href="#top">Back to the start</a>
          </li>
        </ul>
      </nav>
      <p className="footer-note">ZS Leather Accessories. This is a preview: products, prices and pictures are samples, and nothing here can be bought yet.</p>
    </footer>
  )
}

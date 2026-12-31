import { categories, products } from '../data/catalogue'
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
      <nav className="footer-nav" aria-label="Every page">
        {categories.map((c) => (
          <section key={c.id}>
            <h2>
              <a href={`#${c.id}`}>{c.name}</a>
            </h2>
            <ul>
              {products
                .filter((p) => p.category === c.id)
                .map((p) => (
                  <li key={p.id}>
                    <a href={`#${p.id}`}>{p.name}</a>
                  </li>
                ))}
            </ul>
          </section>
        ))}
        <section>
          <h2>ZS Leather</h2>
          <ul>
            <li>
              <a href="#collection">The collection</a>
            </li>
            <li>
              <a href="#everything">Every piece</a>
            </li>
            <li>
              <a href="#about">About us</a>
            </li>
            <li>
              <a href="#contact">Contact us</a>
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
        </section>
      </nav>
      <p className="footer-note">ZS Leather Accessories. This is a preview: products, prices, pictures and our story are samples, and nothing here can be bought yet.</p>
    </footer>
  )
}

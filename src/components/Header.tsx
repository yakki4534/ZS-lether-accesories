import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { categories, NOTICE } from '../data/catalogue'
import { countItems } from '../lib/bag'
import type { Route } from '../lib/route'
import { useBag } from '../lib/store'
import { getTone, onTone } from '../lib/tone'
import { Mark } from './Icons'

export function Lockup() {
  return (
    <span className="lockup">
      <Mark className="lockup-mark" />
      <span className="lockup-words">
        <span className="lockup-zs">ZS Leather</span> <span className="lockup-acc">Accessories</span>
      </span>
    </span>
  )
}

/** From this width the header has room for every link, so there is no menu. Matches the media queries in base.css. */
const ROOMY = '(min-width: 760px)'

export function Header({ onBag, page }: { onBag: () => void; page: Route['page'] }) {
  const stage = useSyncExternalStore(onTone, getTone, getTone)
  const count = countItems(useBag())
  const [menuOpen, setMenuOpen] = useState(false)
  const closeMenu = useCallback(() => setMenuOpen(false), [])
  const here = (p: Route['page']) => (page === p ? 'page' : undefined)
  const bagLabel = (
    <>
      Bag <span className="num header-count">{count}</span>
      <span className="vh">{count === 1 ? ' item' : ' items'}</span>
    </>
  )
  return (
    <header className="header" data-tone={page === 'home' ? stage : 'solid'}>
      <a className="header-home" href="#top" aria-label="ZS Leather Accessories, home">
        <Lockup />
      </a>
      <nav className="header-nav" aria-label="Main">
        <a className="header-link header-wide" href="#collection">
          Collection
        </a>
        <a className="header-link header-wide" href="#about" aria-current={here('about')}>
          <span>About</span>
        </a>
        <a className="header-link header-wide" href="#contact" aria-current={here('contact')}>
          <span>Contact</span>
        </a>
        <button className="header-link" type="button" onClick={onBag} aria-haspopup="dialog">
          {bagLabel}
        </button>
        <button className="header-link header-narrow" type="button" onClick={() => setMenuOpen(true)} aria-haspopup="dialog">
          Menu
        </button>
      </nav>
      <Menu open={menuOpen} onClose={closeMenu}>
        <li>
          <a href="#collection" onClick={closeMenu}>
            Collection
          </a>
          <ul className="menu-kinds">
            {categories.map((c) => (
              <li key={c.id}>
                <a href={`#${c.id}`} onClick={closeMenu}>
                  {c.name}
                </a>
              </li>
            ))}
          </ul>
        </li>
        <li>
          <a href="#about" aria-current={here('about')} onClick={closeMenu}>
            About us
          </a>
        </li>
        <li>
          <a href="#contact" aria-current={here('contact')} onClick={closeMenu}>
            Contact us
          </a>
        </li>
        <li>
          <button
            type="button"
            aria-haspopup="dialog"
            onClick={() => {
              closeMenu()
              onBag()
            }}
          >
            {bagLabel}
          </button>
        </li>
      </Menu>
    </header>
  )
}

/** The phone menu. A native modal dialog, handled like the bag: focus stays inside, Escape closes it, and focus returns to the button. */
function Menu({ open, onClose, children }: { open: boolean; onClose: () => void; children: React.ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null)

  // The header comes before the bag in the page, so when Bag is chosen here this unlocks scrolling just before the bag locks it again.
  useEffect(() => {
    const d = dialog.current!
    if (open && !d.open) {
      d.showModal()
      document.documentElement.classList.add('locked')
    }
    if (!open && d.open) d.close()
    if (!open) document.documentElement.classList.remove('locked')
  }, [open])

  // Back changes the page underneath, and turning a tablet can bring the full header back. Either way the menu is done.
  useEffect(() => {
    if (!open) return
    const roomy = matchMedia(ROOMY)
    addEventListener('hashchange', onClose)
    roomy.addEventListener('change', onClose)
    return () => {
      removeEventListener('hashchange', onClose)
      roomy.removeEventListener('change', onClose)
    }
  }, [open, onClose])

  return (
    <dialog ref={dialog} className="menu" aria-label="Menu" onClose={onClose}>
      <div className="menu-inner">
        <div className="menu-head">
          <Lockup />
          <button className="header-link" type="button" onClick={onClose}>
            Close
          </button>
        </div>
        <nav aria-label="Menu">
          <ul className="menu-list">{children}</ul>
        </nav>
        <p className="notice">{NOTICE}</p>
      </div>
    </dialog>
  )
}

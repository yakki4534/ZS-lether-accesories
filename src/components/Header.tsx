import { useCallback, useEffect, useRef, useState, useSyncExternalStore, type TouchEvent } from 'react'
import { categories, NOTICE } from '../data/catalogue'
import { countItems } from '../lib/bag'
import { kindHash, type Route } from '../lib/route'
import { useBag } from '../lib/store'
import { getTone, onTone } from '../lib/tone'
import { Mark, Minus, Plus } from './Icons'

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

export function Header({ onBag, route }: { onBag: () => void; route: Route }) {
  const { page } = route
  const stage = useSyncExternalStore(onTone, getTone, getTone)
  const count = countItems(useBag())
  const [menuOpen, setMenuOpen] = useState(false)
  const [shopOpen, setShopOpen] = useState(true)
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
      <button className="header-link header-narrow" type="button" onClick={() => setMenuOpen(true)} aria-haspopup="dialog">
        Menu
      </button>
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
        <button className="header-link header-bag" type="button" onClick={onBag} aria-haspopup="dialog">
          {bagLabel}
        </button>
      </nav>
      <Menu open={menuOpen} onClose={closeMenu}>
        <li className="menu-shop" data-open={shopOpen || undefined}>
          <button type="button" aria-expanded={shopOpen} aria-controls="menu-kinds" onClick={() => setShopOpen(!shopOpen)}>
            Shop {shopOpen ? <Minus /> : <Plus />}
          </button>
          <div className="menu-fold" id="menu-kinds" inert={!shopOpen}>
            <ul className="menu-kinds">
              {[...categories.map((c) => ({ id: c.id, name: c.name })), { id: 'all' as const, name: 'See everything' }].map((c) => (
                <li key={c.id}>
                  <a href={kindHash(c.id)} aria-current={route.page === 'shop' && route.kind === c.id ? 'page' : undefined} onClick={closeMenu}>
                    {c.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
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

/** The phone menu: a drawer from the left edge. A native modal dialog, handled like the bag: focus stays inside, Escape closes it, and focus returns to the button. */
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

  // A push back towards the edge it came from puts it away.
  const touch = useRef({ x: 0, y: 0 })
  const start = (e: TouchEvent) => void (touch.current = { x: e.touches[0]!.clientX, y: e.touches[0]!.clientY })
  const end = (e: TouchEvent) => {
    const dx = e.changedTouches[0]!.clientX - touch.current.x
    if (dx < -60 && Math.abs(e.changedTouches[0]!.clientY - touch.current.y) < -dx) onClose()
  }

  return (
    // The drawer fills the dialog, so a press on the dialog itself is a press on the page beside it.
    <dialog ref={dialog} className="menu" aria-label="Menu" onClose={onClose} onClick={(e) => e.target === dialog.current && onClose()} onTouchStart={start} onTouchEnd={end}>
      <div className="menu-inner">
        <div className="menu-head">
          <button className="header-link" type="button" onClick={onClose}>
            Close
          </button>
          <Mark className="lockup-mark" />
        </div>
        <nav aria-label="Menu">
          <ul className="menu-list">{children}</ul>
        </nav>
        <p className="notice">{NOTICE}</p>
      </div>
    </dialog>
  )
}

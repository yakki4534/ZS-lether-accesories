import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { About } from './components/About'
import { BagDrawer } from './components/BagDrawer'
import { Checkout } from './components/Checkout'
import { Collection } from './components/Collection'
import { Contact } from './components/Contact'
import { Footer } from './components/Footer'
import { Grain } from './components/Grain'
import { Header } from './components/Header'
import { Product } from './components/Product'
import { Shop } from './components/Shop'
import { Stage } from './components/Stage'
import { Travel } from './components/Travel'
import { getProduct } from './data/catalogue'
import { kindName, pageKey, parseRoute, shownHash, useHash, type Kind, type Route } from './lib/route'

const SITE = 'ZS Leather Accessories'
const PLACES_KEY = 'zs.demo.places'

function pageTitle(route: Route): string {
  if (route.page === 'home') return SITE
  const name = route.page === 'product' ? getProduct(route.id).name : route.page === 'shop' ? kindName(route.kind) : { checkout: 'Demo checkout', about: 'About us', contact: 'Contact us' }[route.page]
  return `${name} · ${SITE}`
}

export function App() {
  const hash = useHash()
  const route = parseRoute(hash)
  const home = route.page === 'home'
  const [bagOpen, setBagOpen] = useState(false)
  const openBag = useCallback(() => setBagOpen(true), [])
  const closeBag = useCallback(() => setBagOpen(false), [])
  // The group that was open last. It stays in place behind a product, so coming back finds it as it was.
  const [shelf, setShelf] = useState<Kind | null>(null)
  if (route.page === 'shop' && route.kind !== shelf) setShelf(route.kind)
  usePlaces(hash)

  useEffect(() => {
    document.title = pageTitle(route)
  })

  return (
    <>
      <a className="skip" href="#collection">
        Skip to the collection
      </a>
      <Header onBag={openBag} route={route} />
      {/* The homepage stays in place while another page is open. */}
      <main hidden={!home} id="top">
        <Stage active={home} />
        <Collection />
        <Grain active={home} />
        <Travel />
      </main>
      {shelf && (
        <main hidden={route.page !== 'shop'} id="shop">
          <Shop kind={shelf} />
        </main>
      )}
      {route.page === 'product' && (
        <main>
          <Product key={route.id} product={getProduct(route.id)} shelf={shelf} onAdded={openBag} />
        </main>
      )}
      {route.page === 'checkout' && (
        <main>
          <Checkout onBag={openBag} />
        </main>
      )}
      {route.page === 'about' && (
        <main id="about">
          <About />
        </main>
      )}
      {route.page === 'contact' && (
        <main id="contact">
          <Contact />
        </main>
      )}
      <Footer onBag={openBag} />
      <BagDrawer open={bagOpen} onClose={closeBag} />
    </>
  )
}

const remembered = (r: Route) => r.page === 'home' || r.page === 'shop'

/** Remembers where you were on the homepage and in each group, and puts you and the keyboard focus back there. */
function usePlaces(hash: string) {
  const places = useRef<Record<string, number>>({})
  const previous = useRef<string | null>(null)
  const clicked = useRef<{ href: string; back: boolean } | null>(null) // a link was followed, as opposed to Back or Forward
  const correction = useRef(0)

  useEffect(() => {
    history.scrollRestoration = 'manual'
    const save = () => {
      const here = parseRoute(location.hash)
      if (remembered(here) && pageKey(here) === pageKey(parseRoute(shownHash()))) places.current[pageKey(here)] = scrollY
    }
    const note = (e: MouseEvent) => {
      const a = e.target instanceof Element ? e.target.closest<HTMLAnchorElement>('a[href^="#"]') : null
      if (!a) return
      clicked.current = { href: a.getAttribute('href')!, back: 'back' in a.dataset }
      save() // a press can come before the last scroll has been reported
    }
    const store = () => {
      try {
        sessionStorage.setItem(PLACES_KEY, JSON.stringify(places.current))
      } catch {
        /* storage blocked: a reload simply starts at the top */
      }
    }
    addEventListener('click', note, true)
    addEventListener('scroll', save, { passive: true })
    addEventListener('pagehide', store)
    return () => {
      removeEventListener('click', note, true)
      removeEventListener('scroll', save)
      removeEventListener('pagehide', store)
    }
  }, [])

  useLayoutEffect((): void => {
    cancelAnimationFrame(correction.current) // it belonged to the page before this one
    const from = previous.current
    const link = clicked.current
    previous.current = hash
    clicked.current = null
    const to = parseRoute(hash)
    // Returns nothing on purpose: newer browsers hand back a promise from scrollTo, which React would take for a cleanup.
    const jump = (top: number): void => {
      void scrollTo({ top, behavior: 'instant' })
      // A smooth scroll that was still under way can land one more frame after this.
      correction.current = requestAnimationFrame(() => {
        if (scrollY !== top) void scrollTo({ top, behavior: 'instant' })
      })
    }
    const collection = document.getElementById('collection')!
    const toCollection = (): void => void collection.scrollIntoView({ behavior: 'instant' })
    const place = () => places.current[pageKey(to)] ?? 0
    if (from === null) {
      // First load, or a reload.
      try {
        const kept: unknown = JSON.parse(sessionStorage.getItem(PLACES_KEY) ?? '{}')
        for (const [key, y] of Object.entries(kept ?? {})) if (typeof y === 'number') places.current[key] = y
      } catch {
        /* no saved positions */
      }
      return to.page === 'home' && to.at === 'collection' && !place() ? toCollection() : jump(remembered(to) ? place() : 0)
    }
    if (from === hash) return
    const was = parseRoute(from)
    if (to.page === 'home') {
      if (was.page === 'home') {
        // The browser follows links within the homepage by itself; Back and Forward need a hand.
        if (!link) (to.at === 'collection' ? toCollection : () => jump(0))()
        return
      }
      if (link) return to.at === 'collection' ? toCollection() : jump(0)
      return to.at === 'collection' && place() < collection.offsetTop - innerHeight / 2 ? toCollection() : jump(place())
    }
    // Going back into a group finds the piece you left. Following a link to one starts at its top.
    if (to.page === 'shop' && (!link || link.back)) {
      jump(place())
      if (was.page === 'product') document.querySelector<HTMLElement>(`.shop [data-product="${was.id}"]`)?.focus({ preventScroll: true })
      return
    }
    jump(0)
    document.querySelector<HTMLElement>('main:not([hidden]) h1')?.focus({ preventScroll: true })
  }, [hash])
}

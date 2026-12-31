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
import { Stage } from './components/Stage'
import { Travel } from './components/Travel'
import { getProduct } from './data/catalogue'
import { filterActions } from './lib/store'
import { parseRoute, shownHash, useHash, type Route } from './lib/route'

const SITE = 'ZS Leather Accessories'
const SCROLL_KEY = 'zs.demo.scroll'

function pageTitle(route: Route): string {
  if (route.page === 'home') return SITE
  const name = route.page === 'product' ? getProduct(route.id).name : { checkout: 'Demo checkout', about: 'About us', contact: 'Contact us' }[route.page]
  return `${name} · ${SITE}`
}

export function App() {
  const hash = useHash()
  const route = parseRoute(hash)
  const home = route.page === 'home'
  const [bagOpen, setBagOpen] = useState(false)
  const openBag = useCallback(() => setBagOpen(true), [])
  const closeBag = useCallback(() => setBagOpen(false), [])
  useHomeScroll(hash)

  useEffect(() => {
    document.title = pageTitle(route)
  })

  return (
    <>
      <a className="skip" href="#collection">
        Skip to the collection
      </a>
      <Header onBag={openBag} page={route.page} />
      {/* The homepage stays in place while a product is open, so coming back finds the same filter and position. */}
      <main hidden={!home} id="top">
        <Stage onAdded={openBag} active={home} />
        <Collection />
        <Grain active={home} />
        <Travel />
      </main>
      {route.page === 'product' && (
        <main>
          <Product key={route.id} product={getProduct(route.id)} onAdded={openBag} />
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

/** Remembers where you were on the homepage, and puts you and the keyboard focus back there. */
function useHomeScroll(hash: string) {
  const saved = useRef<number | null>(null)
  const previous = useRef<string | null>(null)
  const clicked = useRef<string | null>(null) // a link was followed, as opposed to Back or Forward
  const correction = useRef(0)

  useEffect(() => {
    history.scrollRestoration = 'manual'
    const note = (e: MouseEvent) => {
      const a = e.target instanceof Element ? e.target.closest('a[href^="#"]') : null
      if (!a) return
      clicked.current = a.getAttribute('href')
      save() // a press can come before the last scroll has been reported
    }
    addEventListener('click', note, true)
    const save = () => {
      if (parseRoute(location.hash).page !== 'home' || parseRoute(shownHash()).page !== 'home') return
      saved.current = scrollY
    }
    const store = () => {
      try {
        sessionStorage.setItem(SCROLL_KEY, String(saved.current ?? 0))
      } catch {
        /* storage blocked: a reload simply starts at the top */
      }
    }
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
    if (to.page === 'home' && to.group) filterActions.set(to.group)
    if (from === null) {
      // First load, or a reload.
      if (to.page !== 'home') return jump(0)
      let y = 0
      try {
        y = Number(sessionStorage.getItem(SCROLL_KEY)) || 0
      } catch {
        /* no saved position */
      }
      return y || to.at === 'top' ? jump(y) : toCollection()
    }
    if (from === hash) return
    const was = parseRoute(from)
    if (to.page !== 'home') {
      jump(0)
      document.getElementById('page-title')?.focus({ preventScroll: true })
      return
    }
    if (was.page === 'home') {
      // The browser follows links within the homepage by itself; Back and Forward need a hand.
      if (link && !(to.at === 'collection' && to.group)) return
      return to.at === 'collection' ? toCollection() : jump(0)
    }
    if (link === '#top') return jump(0)
    // From a product, the link to the collection leads back to where you were. From these two it means the collection itself.
    if ((link === '#collection' && (was.page === 'about' || was.page === 'contact')) || (link && to.group)) return toCollection()
    const back = saved.current ?? 0
    if (to.at === 'collection' && back < collection.offsetTop - innerHeight / 2) toCollection()
    else jump(back)
    if (was.page === 'product') document.querySelector<HTMLElement>(`[data-product="${was.id}"]`)?.focus({ preventScroll: true })
  }, [hash])
}

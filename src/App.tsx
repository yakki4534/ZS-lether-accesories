import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { BagDrawer } from './components/BagDrawer'
import { Checkout } from './components/Checkout'
import { Collection } from './components/Collection'
import { Footer } from './components/Footer'
import { Header } from './components/Header'
import { Product } from './components/Product'
import { Stage } from './components/Stage'
import { Travel } from './components/Travel'
import { getProduct } from './data/catalogue'
import { parseRoute, useHash } from './lib/route'

const SITE = 'ZS Leather Accessories'
const SCROLL_KEY = 'zs.demo.scroll'

export function App() {
  const hash = useHash()
  const route = parseRoute(hash)
  const home = route.page === 'home'
  const [bagOpen, setBagOpen] = useState(false)
  const openBag = useCallback(() => setBagOpen(true), [])
  const closeBag = useCallback(() => setBagOpen(false), [])
  useHomeScroll(hash)

  useEffect(() => {
    document.title = route.page === 'product' ? `${getProduct(route.id).name} · ${SITE}` : route.page === 'checkout' ? `Demo checkout · ${SITE}` : SITE
  })

  return (
    <>
      <a className="skip" href="#collection">
        Skip to the collection
      </a>
      <Header onBag={openBag} home={home} />
      {/* The homepage stays in place while a product is open, so coming back finds the same filter and position. */}
      <main hidden={!home} id="top">
        <Stage onAdded={openBag} active={home} />
        <Collection />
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

  useEffect(() => {
    history.scrollRestoration = 'manual'
    const note = (e: MouseEvent) => {
      const a = e.target instanceof Element ? e.target.closest('a[href^="#"]') : null
      if (a) clicked.current = a.getAttribute('href')
    }
    addEventListener('click', note, true)
    const save = () => {
      if (parseRoute(location.hash).page !== 'home') return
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
    const from = previous.current
    const link = clicked.current
    previous.current = hash
    clicked.current = null
    const to = parseRoute(hash)
    // Returns nothing on purpose: newer browsers hand back a promise from scrollTo, which React would take for a cleanup.
    const jump = (top: number): void => {
      void scrollTo({ top, behavior: 'instant' })
      // A smooth scroll that was still under way can land one more frame after this.
      requestAnimationFrame(() => {
        if (Math.abs(scrollY - top) > 1) void scrollTo({ top, behavior: 'instant' })
      })
    }
    const collection = document.getElementById('collection')!
    const toCollection = (): void => void collection.scrollIntoView({ behavior: 'instant' })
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
      if (link) return
      return to.at === 'collection' ? toCollection() : jump(0)
    }
    if (link === '#top') return jump(0)
    const back = saved.current ?? 0
    if (to.at === 'collection' && back < collection.offsetTop - innerHeight / 2) toCollection()
    else jump(back)
    if (was.page === 'product') document.querySelector<HTMLElement>(`[data-product="${was.id}"]`)?.focus({ preventScroll: true })
  }, [hash])
}

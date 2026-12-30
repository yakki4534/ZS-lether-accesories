import { useSyncExternalStore } from 'react'
import { categories, findProduct, type CategoryId } from '../data/catalogue'
import { dissolve, type Moving } from './transition'

export type Route = { page: 'home'; at: 'top' | 'collection'; group?: CategoryId } | { page: 'product'; id: string } | { page: 'checkout' } | { page: 'about' } | { page: 'contact' }

/** Plain hashes only (#collection, #wallets, #weekender, #checkout, #about), so the site works from any folder or host. */
export function parseRoute(hash: string): Route {
  const name = hash.replace(/^#/, '')
  if (name === 'checkout' || name === 'about' || name === 'contact') return { page: name }
  if (findProduct(name)) return { page: 'product', id: name }
  const group = categories.find((c) => c.id === name)?.id
  if (group) return { page: 'home', at: 'collection', group }
  return { page: 'home', at: name === 'collection' ? 'collection' : 'top' }
}
/** The page that is on screen. It follows the address a moment later, so the change can be made as one movement. */
let shown = typeof location === 'undefined' ? '' : location.hash
export const shownHash = () => shown

const samePage = (a: Route, b: Route) => a.page === b.page && (a.page !== 'product' || b.page !== 'product' || a.id === b.id)
const inTile = (id: string) => `[data-product="${id}"] .photo`
const inGallery = '.gallery-strip li:not([aria-hidden]) .photo'
/** The picture that carries across: from a tile into the page it opens, and back again. */
function carried(from: Route, to: Route): Moving {
  if (to.page === 'product')
    return {
      from: [...document.querySelectorAll(inTile(to.id))].find((el) => el.getClientRects().length),
      to: () => document.querySelector(inGallery),
    }
  if (from.page === 'product' && to.page === 'home') return { from: document.querySelector(inGallery), to: () => document.querySelector(`.collection ${inTile(from.id)}`) }
  return {}
}

const subscribe = (cb: () => void) => {
  const follow = () => {
    const [from, to] = [parseRoute(shown), parseRoute(location.hash)]
    const change = () => {
      shown = location.hash
      cb()
    }
    // Links within a page scroll; only a new page is a new picture.
    if (samePage(from, to)) change()
    else dissolve(change, carried(from, to))
  }
  addEventListener('hashchange', follow)
  return () => removeEventListener('hashchange', follow)
}
export const useHash = () => useSyncExternalStore(subscribe, shownHash, () => '')

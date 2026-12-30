import { useSyncExternalStore } from 'react'
import { findProduct } from '../data/catalogue'

export type Route = { page: 'home'; at: 'top' | 'collection' } | { page: 'product'; id: string } | { page: 'checkout' }

/** Plain hashes only (#collection, #weekender, #checkout), so the site works from any folder or host. */
export function parseRoute(hash: string): Route {
  const name = hash.replace(/^#/, '')
  if (name === 'checkout') return { page: 'checkout' }
  if (findProduct(name)) return { page: 'product', id: name }
  return { page: 'home', at: name === 'collection' ? 'collection' : 'top' }
}
const subscribe = (cb: () => void) => {
  addEventListener('hashchange', cb)
  return () => removeEventListener('hashchange', cb)
}
export const useHash = () => useSyncExternalStore(subscribe, () => location.hash, () => '')

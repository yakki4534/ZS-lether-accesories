import { useSyncExternalStore } from 'react'
import { getFinish, getProduct, type CategoryId, type Finish } from '../data/catalogue'
import { addLine, parseBag, removeLine, setQty, type Bag, type NewLine } from './bag'

/** A tiny observable value, saved on this device when storage is available. */
function persisted<T>(key: string, parse: (raw: string | null) => T) {
  let value = parse(read(key))
  const listeners = new Set<() => void>()
  const emit = () => listeners.forEach((l) => l())
  if (typeof window !== 'undefined')
    window.addEventListener('storage', (e) => {
      if (e.key === key) {
        value = parse(e.newValue)
        emit()
      }
    })
  return {
    get: () => value,
    set(next: T) {
      if (Object.is(next, value)) return
      value = next
      try {
        localStorage.setItem(key, JSON.stringify(next))
      } catch {
        /* private mode or blocked storage: the bag still works for this visit */
      }
      emit()
    },
    subscribe(l: () => void) {
      listeners.add(l)
      return () => void listeners.delete(l)
    },
  }
}

function read(key: string): string | null {
  try {
    return localStorage.getItem(key)
  } catch {
    return null
  }
}

const bagStore = persisted<Bag>('zs.demo.bag', parseBag)

type Finishes = Readonly<Record<string, string>>
const finishStore = persisted<Finishes>('zs.demo.finish', (raw) => {
  try {
    const v: unknown = raw ? JSON.parse(raw) : null
    if (typeof v !== 'object' || v === null) return {}
    return Object.fromEntries(Object.entries(v).filter((e): e is [string, string] => typeof e[1] === 'string'))
  } catch {
    return {}
  }
})

export const bagActions = {
  add: (line: NewLine) => bagStore.set(addLine(bagStore.get(), line)),
  setQty: (key: string, qty: number) => bagStore.set(setQty(bagStore.get(), key, qty)),
  remove: (key: string) => bagStore.set(removeLine(bagStore.get(), key)),
  clear: () => bagStore.set([]),
}
export const useBag = (): Bag => useSyncExternalStore(bagStore.subscribe, bagStore.get, bagStore.get)

export const finishActions = {
  setMany: (chosen: readonly (readonly [productId: string, finishId: string])[]) => finishStore.set({ ...finishStore.get(), ...Object.fromEntries(chosen) }),
}

/** The chosen finish for a product, shared by the homepage, the tiles and the product page. */
export function useFinish(productId: string): [Finish, (id: string) => void] {
  const all = useSyncExternalStore(finishStore.subscribe, finishStore.get, finishStore.get)
  return [getFinish(getProduct(productId), all[productId]), (id) => finishStore.set({ ...finishStore.get(), [productId]: id })]
}

/** Which group the collection is showing. A link such as #bags sets it, and so do the buttons above the grid. */
let filter: CategoryId | 'all' = 'all'
const filterListeners = new Set<() => void>()
export const filterActions = {
  set(next: CategoryId | 'all') {
    if (next === filter) return
    filter = next
    filterListeners.forEach((l) => l())
  },
}
const onFilter = (l: () => void) => {
  filterListeners.add(l)
  return () => void filterListeners.delete(l)
}
export const useFilter = () => useSyncExternalStore(onFilter, () => filter, () => filter)

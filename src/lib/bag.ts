import { findProduct, type Product } from '../data/catalogue'

export interface BagLine {
  productId: string
  finishId: string
  size?: string
  qty: number
}
export type Bag = readonly BagLine[]
export type NewLine = Omit<BagLine, 'qty'>

export const MAX_QTY = 10

/** Two lines are the same line only if product, colour and size all match. */
export const lineKey = (l: NewLine): string => [l.productId, l.finishId, l.size ?? ''].join('/')

const clamp = (n: number) => Math.min(MAX_QTY, Math.max(1, Math.floor(n)))

/** Checks a line against the catalogue: known product, known finish, and a valid size when one is needed. */
export function isSellable(l: NewLine, find: (id: string) => Product | undefined = findProduct): boolean {
  const p = find(l.productId)
  if (!p || !p.finishes.some((f) => f.id === l.finishId)) return false
  return p.sizes ? l.size !== undefined && p.sizes.options.includes(l.size) : l.size === undefined
}

export function addLine(bag: Bag, line: NewLine, qty = 1): Bag {
  if (!isSellable(line)) return bag
  const key = lineKey(line)
  if (bag.some((l) => lineKey(l) === key)) return bag.map((l) => (lineKey(l) === key ? { ...l, qty: clamp(l.qty + qty) } : l))
  return [...bag, { ...line, qty: clamp(qty) }]
}

export const setQty = (bag: Bag, key: string, qty: number): Bag =>
  qty < 1 ? removeLine(bag, key) : bag.map((l) => (lineKey(l) === key ? { ...l, qty: clamp(qty) } : l))

export const removeLine = (bag: Bag, key: string): Bag => bag.filter((l) => lineKey(l) !== key)

export const unitPence = (l: NewLine): number => findProduct(l.productId)?.pricePence ?? 0
export const linePence = (l: BagLine): number => unitPence(l) * l.qty
export const subtotalPence = (bag: Bag): number => bag.reduce((sum, l) => sum + linePence(l), 0)
export const countItems = (bag: Bag): number => bag.reduce((sum, l) => sum + l.qty, 0)

/** Reads a saved bag defensively: anything the catalogue no longer sells is dropped. */
export function parseBag(json: string | null): Bag {
  if (!json) return []
  try {
    const raw: unknown = JSON.parse(json)
    if (!Array.isArray(raw)) return []
    return raw.reduce<Bag>((bag, r: unknown) => {
      if (typeof r !== 'object' || r === null) return bag
      const { productId, finishId, size, qty } = r as Record<string, unknown>
      if (typeof productId !== 'string' || typeof finishId !== 'string' || typeof qty !== 'number' || !(qty >= 1)) return bag
      return addLine(bag, { productId, finishId, ...(typeof size === 'string' ? { size } : {}) }, qty)
    }, [])
  } catch {
    return []
  }
}

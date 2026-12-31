import { describe, expect, it } from 'vitest'
import { categories, getProduct, products } from '../src/data/catalogue'
import { addLine, countItems, lineKey, MAX_QTY, parseBag, removeLine, setQty, subtotalPence, type Bag } from '../src/lib/bag'
import { formatPence } from '../src/lib/price'

const cognac = { productId: 'fold-cardholder', finishId: 'cognac' }
const espresso = { productId: 'fold-cardholder', finishId: 'espresso' }
const bifold = { productId: 'classic-bifold', finishId: 'black' }
const belt = (size: string) => ({ productId: 'reversible-belt', finishId: 'black-cognac', size })
const total = (b: Bag) => formatPence(subtotalPence(b))

describe('the brief’s bag test', () => {
  it('goes £177, £128, £49', () => {
    let bag: Bag = []
    bag = addLine(bag, cognac)
    bag = addLine(bag, cognac)
    bag = addLine(bag, bifold)
    expect(bag).toHaveLength(2)
    expect(total(bag)).toBe('£177')
    bag = setQty(bag, lineKey(cognac), 1)
    expect(total(bag)).toBe('£128')
    bag = removeLine(bag, lineKey(bifold))
    expect(total(bag)).toBe('£49')
  })
  it('keeps a different colour on its own line', () => {
    const bag = addLine(addLine([], cognac), espresso)
    expect(bag.map((l) => l.finishId)).toEqual(['cognac', 'espresso'])
    expect(total(bag)).toBe('£98')
  })
  it('keeps two belt sizes apart and merges the same size', () => {
    const bag = addLine(addLine(addLine([], belt('32')), belt('34')), belt('32'))
    expect(bag.map((l) => [l.size, l.qty])).toEqual([['32', 2], ['34', 1]])
    expect(countItems(bag)).toBe(3)
  })
})

describe('bag rules', () => {
  it('refuses a belt without a size, an unknown size, or an unknown finish', () => {
    expect(addLine([], { productId: 'reversible-belt', finishId: 'black-cognac' })).toEqual([])
    expect(addLine([], belt('31'))).toEqual([])
    expect(addLine([], { productId: 'fold-cardholder', finishId: 'pink' })).toEqual([])
  })
  it('removes a line at zero and caps the quantity', () => {
    const bag = addLine([], cognac)
    expect(setQty(bag, lineKey(cognac), 0)).toEqual([])
    expect(setQty(bag, lineKey(cognac), 99)[0]?.qty).toBe(MAX_QTY)
  })
  it('never changes the bag it was given', () => {
    const bag = Object.freeze(addLine([], cognac))
    addLine(bag, cognac)
    expect(bag[0]?.qty).toBe(1)
  })
  it('survives damaged or outdated saved data', () => {
    expect(parseBag(null)).toEqual([])
    expect(parseBag('{oops')).toEqual([])
    expect(parseBag('{"a":1}')).toEqual([])
    expect(parseBag(JSON.stringify([{ ...cognac, qty: 2 }, { productId: 'gone', finishId: 'x', qty: 1 }, { ...bifold, qty: -1 }, null]))).toEqual([{ ...cognac, qty: 2 }])
  })
})

describe('catalogue', () => {
  it('matches the brief', () => {
    const prices = new Map(products.map((p) => [p.name, p.pricePence]))
    for (const [name, pence] of [
      ['Fold Cardholder', 4900], ['Classic Bifold', 7900], ['Zip Pouch', 6500], ['Loop Keyring', 2500],
      ['Reversible Belt', 8900], ['Passport Cover', 6900], ['Travel Wash Bag', 12900], ['Weekender', 29500],
    ] as const) expect([name, prices.get(name)]).toEqual([name, pence])
    expect(getProduct('reversible-belt').sizes?.options).toEqual(expect.arrayContaining(['30', '32', '34', '36', '38']))
  })
  it('has unique ids and pairings that exist', () => {
    expect(new Set(products.map((p) => p.id)).size).toBe(products.length)
    for (const p of products) for (const id of p.pairsWith) expect(getProduct(id).id).not.toBe(p.id)
  })
  it('puts every piece in a group, and leaves no group empty', () => {
    for (const c of categories) expect(products.filter((p) => p.category === c.id).length).toBeGreaterThan(0)
    for (const p of products) {
      expect(p.finishes.length).toBeGreaterThanOrEqual(2)
      expect(p.dimensions.length).toBeGreaterThan(0)
      expect(p.pairsWith.length).toBeGreaterThan(0)
    }
  })
  it('puts a real picture on every box', () => {
    for (const c of categories) expect(getProduct(c.cover.product).finishes.map((f) => f.id)).toContain(c.cover.finish)
  })
  it('keeps product addresses clear of page and group addresses', () => {
    const taken = new Set<string>([...categories.map((c) => c.id), 'collection', 'everything', 'about', 'contact', 'bag', 'checkout', 'settings', 'sidebar', 'customize', 'upgrade', 'downloads'])
    expect(products.filter((p) => taken.has(p.id))).toEqual([])
  })
  it('formats pounds, with pence only when needed', () => {
    expect([4900, 29500, 4950].map(formatPence)).toEqual(['£49', '£295', '£49.50'])
  })
})

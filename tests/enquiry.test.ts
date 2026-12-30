import { describe, expect, it } from 'vitest'
import { products } from '../src/data/catalogue'
import { categories } from '../src/data/contact'
import { asksForPiece, checkEmail, emptyEnquiry, FIELDS, MESSAGE_MAX, sizingHint, UNSURE, validateEnquiry, type Enquiry } from '../src/lib/enquiry'

const good: Enquiry = { name: 'A. Visitor', email: 'visitor@example.com', category: 'other', piece: '', message: 'Do you have a shop I can visit?' }
const wrong = (change: Partial<Enquiry>) => Object.keys(validateEnquiry({ ...good, ...change }))

describe('the enquiry form', () => {
  it('accepts a complete enquiry in every category', () => {
    expect(validateEnquiry(good)).toEqual({})
    for (const c of categories) expect(wrong({ category: c.id, piece: products[0]!.id })).toEqual([])
  })
  it('asks for everything that is missing, in the order of the page', () => {
    const errors = Object.keys(validateEnquiry(emptyEnquiry))
    expect(errors).toEqual(['name', 'email', 'category', 'message'])
    expect(FIELDS.filter((f) => errors.includes(f))).toEqual(errors)
  })
  it('treats spaces as empty', () => {
    expect(wrong({ name: '   ' })).toEqual(['name'])
    expect(wrong({ message: ' \n ' })).toEqual(['message'])
  })
  it('refuses a category that is not on the list', () => {
    expect(wrong({ category: 'refund' as Enquiry['category'] })).toEqual(['category'])
  })
})

describe('which piece', () => {
  it('is asked for with product and sizing questions only', () => {
    expect(categories.filter((c) => asksForPiece(c.id)).map((c) => c.id)).toEqual(['product', 'sizing'])
    expect(wrong({ category: 'product' })).toEqual(['piece'])
    expect(wrong({ category: 'sizing' })).toEqual(['piece'])
    expect(wrong({ category: 'order' })).toEqual([])
  })
  it('must be in the catalogue, or be the "not sure" option', () => {
    expect(wrong({ category: 'product', piece: 'umbrella' })).toEqual(['piece'])
    expect(wrong({ category: 'product', piece: UNSURE })).toEqual([])
    for (const p of products) expect(wrong({ category: 'sizing', piece: p.id })).toEqual([])
  })
})

describe('email', () => {
  it('accepts ordinary addresses, with spaces around them ignored', () => {
    for (const e of ['a@b.uk', 'first.last+tag@mail.example.co.uk', ' visitor@example.com ', 'o’neil@example.com']) expect(checkEmail(e)).toBeUndefined()
  })
  it('says what is wrong with the rest', () => {
    expect(checkEmail('')).toMatch(/Enter your email/)
    expect(checkEmail('visitor')).toMatch(/Add the @/)
    expect(checkEmail('@example.com')).toMatch(/before the @/)
    expect(checkEmail('visitor@')).toMatch(/after the @/)
    expect(checkEmail('a@b@example.com')).toMatch(/only one @/)
    expect(checkEmail('visi tor@example.com')).toMatch(/space/)
    for (const e of ['visitor@example', 'visitor@example.', 'visitor@.com', 'visitor@example..com', 'visitor@example.c']) expect(checkEmail(e)).toMatch(/\.co\.uk/)
  })
})

describe('message', () => {
  it('needs a sentence and has a limit', () => {
    expect(validateEnquiry({ ...good, message: 'Hi' }).message).toMatch(/little more/)
    expect(wrong({ message: 'x'.repeat(MESSAGE_MAX) })).toEqual([])
    expect(validateEnquiry({ ...good, message: 'x'.repeat(MESSAGE_MAX + 1) }).message).toBe('Shorten your message to 2,000 characters. It has 2,001.')
  })
})

describe('sizing pointer', () => {
  it('reads sizes and measurements from the piece', () => {
    const strap = { name: 'Strap', dimensions: [], sizes: { label: 'Width', unit: 'mm', options: ['18', '20', '22'], hint: 'Measure between the lugs.' } }
    expect(sizingHint(strap)).toBe('Measure between the lugs. Sizes run from 18 to 22 mm.')
    const { name, dimensions } = strap
    expect(sizingHint({ name, dimensions: [...dimensions, { label: 'Width', value: '10 mm' }, { label: 'Height', value: '7 mm' }] })).toBe('The Strap comes in one size. Width: 10 mm. Height: 7 mm.')
    expect(sizingHint(undefined)).toMatch(/bank card/)
    for (const p of products) expect(sizingHint(p).length).toBeLessThan(200)
  })
})

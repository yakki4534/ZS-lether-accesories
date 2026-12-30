/** The enquiry form's rules, as plain functions. Nothing here sends or stores anything. */
import { findProduct, type Product } from '../data/catalogue'
import { categories, type EnquiryCategory } from '../data/contact'

export interface Enquiry {
  name: string
  email: string
  category: EnquiryCategory | ''
  /** A product id, or UNSURE. Only asked for with a product or sizing question. */
  piece: string
  message: string
}
export type Field = keyof Enquiry
export type Errors = Partial<Record<Field, string>>

export const UNSURE = 'unsure'
export const MESSAGE_MAX = 2000
/** In the order they appear on the page, which is also the order of the error summary. */
export const FIELDS: readonly Field[] = ['name', 'email', 'category', 'piece', 'message']
export const emptyEnquiry: Enquiry = { name: '', email: '', category: '', piece: '', message: '' }

export const asksForPiece = (category: Enquiry['category']) => category === 'product' || category === 'sizing'

export function checkEmail(raw: string): string | undefined {
  const email = raw.trim()
  if (!email) return 'Enter your email address, so there is somewhere to reply.'
  if (/\s/.test(email)) return 'Take the space out of the email address.'
  const parts = email.split('@')
  if (parts.length === 1) return 'Add the @ and what follows it, as in name@example.com.'
  if (parts.length > 2) return 'Use only one @ in the email address.'
  const [before, after] = parts as [string, string]
  if (!before) return 'Add the part before the @, as in name@example.com.'
  if (!after) return 'Finish the address after the @, as in name@example.com.'
  if (!/^[^.]+(\.[^.]+)+$/.test(after) || /\.[^.]$/.test(after)) return 'Check the part after the @. It should end in something like .com or .co.uk.'
  return undefined
}

function checkMessage(raw: string): string | undefined {
  const message = raw.trim()
  if (!message) return 'Write your message, even if it is only a line.'
  if (message.length < 10) return 'Add a little more detail. One sentence is enough.'
  if (message.length > MESSAGE_MAX) return `Shorten your message to ${MESSAGE_MAX.toLocaleString('en-GB')} characters. It has ${message.length.toLocaleString('en-GB')}.`
  return undefined
}

/** One message for each field that needs attention. An empty result means the enquiry is ready. */
export function validateEnquiry(e: Enquiry): Errors {
  const errors: Errors = {}
  const add = (field: Field, message: string | undefined) => {
    if (message) errors[field] = message
  }
  add('name', e.name.trim() ? undefined : 'Enter your full name, so we know who we are writing to.')
  add('email', checkEmail(e.email))
  add('category', categories.some((c) => c.id === e.category) ? undefined : 'Choose what your enquiry is about.')
  if (asksForPiece(e.category)) add('piece', e.piece === UNSURE || findProduct(e.piece) ? undefined : 'Choose the piece you are asking about. If it is more than one, pick the last option.')
  add('message', checkMessage(e.message))
  return errors
}

/** How the chosen piece is measured, read from the catalogue so that it stays true when the catalogue changes. */
export function sizingHint(piece: Pick<Product, 'name' | 'sizes' | 'dimensions'> | undefined): string {
  if (!piece) return 'Belts go by the size you wear in trousers. Every piece has its measurements on its own page, drawn beside a bank card.'
  if (piece.sizes) {
    const { options, unit, hint } = piece.sizes
    return `${hint} Sizes run from ${options[0]} to ${options.at(-1)} ${unit}.`
  }
  return `The ${piece.name} comes in one size. ${piece.dimensions.map((d) => `${d.label}: ${d.value}`).join('. ')}.`
}

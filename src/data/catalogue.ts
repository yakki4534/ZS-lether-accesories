/**
 * The whole shop reads from this file. Every name, price and size here is a
 * sample: replace the entries to change the store. Prices are in pence, and
 * every price, line total and subtotal on the site is calculated from them.
 */

export type LeatherId = 'cognac' | 'espresso' | 'black' | 'tan' | 'oxblood' | 'forest'
export type CategoryId = 'wallets' | 'everyday' | 'travel'
export type ShotId = 'main' | 'alt' | 'detail'

export interface Finish {
  /** Unique within its product; also the image folder name. */
  id: string
  name: string
  /** One leather, or two for a reversible piece. */
  leathers: readonly [LeatherId] | readonly [LeatherId, LeatherId]
}

export interface Product {
  id: string
  name: string
  category: CategoryId
  pricePence: number
  /** One line, used on tiles and in the bag. */
  line: string
  description: string
  details: readonly string[]
  dimensions: readonly { label: string; value: string }[]
  /** Outline used for the "beside a bank card" drawing, in millimetres. */
  outline: { shape: 'case' | 'bag' | 'strap' | 'loop'; width: number; height: number; radius: number }
  finishes: readonly [Finish, ...Finish[]]
  /** When present, a size must be chosen before the piece can be added. */
  sizes?: { label: string; unit: string; options: readonly string[]; hint: string }
  /** What each photograph shows. `{finish}` is replaced with the finish name. */
  shots: Record<ShotId, { label: string; alt: string }>
  pairsWith: readonly string[]
}

const one = (id: LeatherId, name: string): Finish => ({ id, name, leathers: [id] })
const COGNAC = one('cognac', 'Cognac')
const ESPRESSO = one('espresso', 'Espresso')
const BLACK = one('black', 'Black')
const TAN = one('tan', 'Tan')
const OXBLOOD = one('oxblood', 'Oxblood')
const FOREST = one('forest', 'Forest')

export const categories: readonly { id: CategoryId; name: string }[] = [
  { id: 'wallets', name: 'Wallets' },
  { id: 'everyday', name: 'Everyday' },
  { id: 'travel', name: 'Travel' },
]

export const products: readonly Product[] = [
  {
    id: 'fold-cardholder',
    name: 'Fold Cardholder',
    category: 'wallets',
    pricePence: 4900,
    line: 'Four cards and a folded note.',
    description:
      'One piece of leather, folded once at the base and stitched up both sides. Two angled pockets show the top of each card, so you reach for the right one without looking twice.',
    details: ['Two angled card pockets', 'Open centre for more cards or a folded note', 'Folded base, with no seam along the bottom', 'Pressed ZS mark on the front'],
    dimensions: [
      { label: 'Width', value: '102 mm' },
      { label: 'Height', value: '74 mm' },
      { label: 'Depth, empty', value: '6 mm' },
    ],
    outline: { shape: 'case', width: 102, height: 74, radius: 6 },
    finishes: [COGNAC, ESPRESSO, BLACK],
    shots: {
      main: { label: 'Front', alt: '{finish} Fold Cardholder standing upright, with one card in an angled pocket and another behind it' },
      alt: { label: 'From above', alt: '{finish} Fold Cardholder turned to show its two angled pockets from above, with an ivory card in the front one' },
      detail: { label: 'Edge', alt: 'Close view of the {finish} Fold Cardholder’s stitched side and painted edges' },
    },
    pairsWith: ['classic-bifold', 'loop-keyring', 'passport-cover'],
  },
  {
    id: 'classic-bifold',
    name: 'Classic Bifold',
    category: 'wallets',
    pricePence: 7900,
    line: 'Six card slots around a full note pocket.',
    description:
      'The wallet you already know how to use. Notes lie flat along the back, cards sit in two stepped banks of three, and it closes flat over both.',
    details: ['Six stepped card slots', 'Full-length note pocket', 'Stitched all the way round', 'Pressed ZS mark on the front corner'],
    dimensions: [
      { label: 'Width, closed', value: '112 mm' },
      { label: 'Height', value: '92 mm' },
      { label: 'Depth, empty', value: '14 mm' },
    ],
    outline: { shape: 'case', width: 112, height: 92, radius: 8 },
    finishes: [ESPRESSO, BLACK, TAN],
    shots: {
      main: { label: 'Front', alt: '{finish} Classic Bifold standing slightly open, its stitched front cover facing us' },
      alt: { label: 'Open', alt: '{finish} Classic Bifold opened out to show two banks of card slots, two cards in place' },
      detail: { label: 'Corner', alt: 'Close view of the {finish} Classic Bifold’s rounded corner, stitching and painted edge' },
    },
    pairsWith: ['fold-cardholder', 'reversible-belt', 'loop-keyring'],
  },
  {
    id: 'zip-pouch',
    name: 'Zip Pouch',
    category: 'everyday',
    pricePence: 6500,
    line: 'A flat home for cables, pens and receipts.',
    description:
      'A slim pouch for the small things that sink to the bottom of a bag. The zip runs the full width, and its leather pull is easy to find by touch.',
    details: ['Full-width brass-toned zip', 'Stitched leather zip pull', 'One open compartment', 'Lies flat beside a tablet or notebook'],
    dimensions: [
      { label: 'Width', value: '188 mm' },
      { label: 'Height', value: '128 mm' },
      { label: 'Depth', value: '14 mm' },
    ],
    outline: { shape: 'case', width: 188, height: 128, radius: 13 },
    finishes: [OXBLOOD, COGNAC, BLACK],
    shots: {
      main: { label: 'Front', alt: '{finish} Zip Pouch upright, with a brass-toned zip running the full width near the top' },
      alt: { label: 'Laid flat', alt: '{finish} Zip Pouch lying flat at an angle, zip closed' },
      detail: { label: 'Zip', alt: 'Close view of the {finish} Zip Pouch’s zip teeth, slider and stitched leather pull' },
    },
    pairsWith: ['travel-wash-bag', 'loop-keyring', 'classic-bifold'],
  },
  {
    id: 'loop-keyring',
    name: 'Loop Keyring',
    category: 'everyday',
    pricePence: 2500,
    line: 'One strap, looped and riveted.',
    description:
      'A short strap folded into a loop wide enough for a finger or a belt. Easy to spot on a table, and easy to find in a pocket.',
    details: ['Brass-toned split ring', 'Single rivet and eyelet', 'Loop fits over a finger or a belt', 'Stitched along both edges'],
    dimensions: [
      { label: 'Length, with ring', value: '124 mm' },
      { label: 'Loop', value: '48 mm' },
      { label: 'Strap', value: '17 mm' },
    ],
    outline: { shape: 'loop', width: 124, height: 48, radius: 24 },
    finishes: [TAN, ESPRESSO, BLACK],
    shots: {
      main: { label: 'Loop', alt: '{finish} Loop Keyring lying on its side, showing the open leather loop and brass-toned ring' },
      alt: { label: 'With keys', alt: '{finish} Loop Keyring with two keys on the ring' },
      detail: { label: 'Rivet', alt: 'Close view of the {finish} Loop Keyring’s eyelet, rivet and layered strap edge' },
    },
    pairsWith: ['fold-cardholder', 'zip-pouch', 'reversible-belt'],
  },
  {
    id: 'reversible-belt',
    name: 'Reversible Belt',
    category: 'everyday',
    pricePence: 8900,
    line: 'Two colours. Turn it over to change.',
    description:
      'Black on one face, a warm brown on the other. Turn the strap over and the second colour is ready, with the same buckle and the same row of stitching.',
    details: ['Two finished faces', 'Brass-toned buckle', 'Wide stitched keeper', 'Five holes, sized from the middle one'],
    dimensions: [
      { label: 'Strap width', value: '34 mm' },
      { label: 'Thickness', value: '4 mm' },
      { label: 'Waist sizes', value: '30 to 38 in' },
    ],
    outline: { shape: 'strap', width: 220, height: 34, radius: 4 },
    finishes: [
      { id: 'black-cognac', name: 'Black and Cognac', leathers: ['black', 'cognac'] },
      { id: 'black-espresso', name: 'Black and Espresso', leathers: ['black', 'espresso'] },
    ],
    sizes: { label: 'Waist size', unit: 'in', options: ['30', '32', '34', '36', '38'], hint: 'Choose the size you wear in trousers.' },
    shots: {
      main: { label: 'Coiled', alt: '{finish} Reversible Belt coiled on its edge, black face outward, with a brass-toned buckle at the front' },
      alt: { label: 'Reversed', alt: '{finish} Reversible Belt with a half turn in the strap, showing both of its colours' },
      detail: { label: 'Buckle', alt: 'Close view of the {finish} Reversible Belt’s buckle, keeper and stitching' },
    },
    pairsWith: ['classic-bifold', 'loop-keyring', 'weekender'],
  },
  {
    id: 'passport-cover',
    name: 'Passport Cover',
    category: 'travel',
    pricePence: 6900,
    line: 'Passport inside, boarding pass outside.',
    description:
      'A slim cover with an angled pocket on the front for the boarding pass you keep being asked for. The passport tucks in behind, out of sight until you need it.',
    details: ['Angled outer pocket for a boarding pass', 'Tucked sleeve for one passport', 'Extra slot inside for a card or stub', 'Opens flat'],
    dimensions: [
      { label: 'Width, closed', value: '103 mm' },
      { label: 'Height', value: '142 mm' },
      { label: 'Depth, empty', value: '10 mm' },
    ],
    outline: { shape: 'case', width: 103, height: 142, radius: 8 },
    finishes: [FOREST, COGNAC, BLACK],
    shots: {
      main: { label: 'Front', alt: '{finish} Passport Cover standing slightly open, with an angled pocket on its front' },
      alt: { label: 'Open', alt: '{finish} Passport Cover opened out, a dark passport tucked into the right side' },
      detail: { label: 'Pocket', alt: 'Close view of the {finish} Passport Cover’s angled pocket and its painted edge' },
    },
    pairsWith: ['weekender', 'fold-cardholder', 'travel-wash-bag'],
  },
  {
    id: 'travel-wash-bag',
    name: 'Travel Wash Bag',
    category: 'travel',
    pricePence: 12900,
    line: 'Opens wide, stands on its own.',
    description:
      'A boxy bag that stays upright by the basin. The zip runs the whole length of the top, and the end handle gives you something to grab or hang.',
    details: ['Full-length top zip', 'Grab handle at one end', 'Flat base, so it stands unaided', 'Painted edge along both end panels'],
    dimensions: [
      { label: 'Length', value: '270 mm' },
      { label: 'Height', value: '143 mm' },
      { label: 'Depth', value: '115 mm' },
    ],
    outline: { shape: 'case', width: 270, height: 143, radius: 22 },
    finishes: [ESPRESSO, TAN, BLACK],
    shots: {
      main: { label: 'Side', alt: '{finish} Travel Wash Bag standing on its base, zip closed, with a leather handle at the end' },
      alt: { label: 'End handle', alt: '{finish} Travel Wash Bag seen from the end, showing its curved grab handle and long top zip' },
      detail: { label: 'Zip', alt: 'Close view of the {finish} Travel Wash Bag’s zip, leather pull and stitched top edge' },
    },
    pairsWith: ['weekender', 'zip-pouch', 'passport-cover'],
  },
  {
    id: 'weekender',
    name: 'Weekender',
    category: 'travel',
    pricePence: 29500,
    line: 'Two nights, one bag.',
    description:
      'A soft-sided holdall with rolled handles long enough for the crook of your arm. The straps run right down to the base, and a stitched panel covers the part that meets the floor.',
    details: ['Full-length top zip', 'Rolled handles on brass-toned loops', 'Stitched lower panel', 'Rings at both ends for a shoulder strap'],
    dimensions: [
      { label: 'Length', value: '520 mm' },
      { label: 'Height, to the zip', value: '290 mm' },
      { label: 'Depth', value: '240 mm' },
    ],
    outline: { shape: 'bag', width: 520, height: 290, radius: 60 },
    finishes: [COGNAC, ESPRESSO, BLACK],
    shots: {
      main: { label: 'Front', alt: '{finish} Weekender holdall standing upright, rolled handles raised' },
      alt: { label: 'Other side', alt: '{finish} Weekender holdall turned to show its end panel, ring and top zip' },
      detail: { label: 'Handle', alt: 'Close view of the {finish} Weekender’s brass-toned loop, handle and stitched strap' },
    },
    pairsWith: ['passport-cover', 'travel-wash-bag', 'reversible-belt'],
  },
]

export const HERO_ID = 'fold-cardholder'
export const NOTICE = 'Preview collection · Sample products and prices'

const byId = new Map(products.map((p) => [p.id, p]))
export const findProduct = (id: string): Product | undefined => byId.get(id)
export function getProduct(id: string): Product {
  const p = byId.get(id)
  if (!p) throw new Error(`Unknown product: ${id}`)
  return p
}
export const getFinish = (p: Product, id: string | undefined): Finish => p.finishes.find((f) => f.id === id) ?? p.finishes[0]
export const altText = (p: Product, f: Finish, shot: ShotId): string => p.shots[shot].alt.replace('{finish}', f.name)

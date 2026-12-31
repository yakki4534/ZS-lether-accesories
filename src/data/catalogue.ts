/**
 * The whole shop reads from this file. Every name, price and size here is a
 * sample: replace the entries to change the store. Prices are in pence, and
 * every price, line total and subtotal on the site is calculated from them.
 */

/** Every leather the shop uses. The id is also the name of its swatch picture. */
export const leathers = {
  cognac: 'Cognac',
  espresso: 'Espresso',
  black: 'Black',
  tan: 'Tan',
  chestnut: 'Chestnut',
  oxblood: 'Oxblood',
  forest: 'Forest',
  navy: 'Navy',
  stone: 'Stone',
} as const
export type LeatherId = keyof typeof leathers
export type CategoryId = 'wallets' | 'card-holders' | 'belts' | 'watch-straps' | 'bags' | 'travel'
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
  outline: { shape: 'case' | 'bag' | 'frame' | 'brief' | 'strap' | 'watch' | 'loop'; width: number; height: number; radius: number }
  finishes: readonly [Finish, ...Finish[]]
  /** When present, a size must be chosen before the piece can be added. */
  sizes?: { label: string; unit: string; options: readonly string[]; hint: string }
  /** What each photograph shows. `{finish}` is replaced with the finish name. */
  shots: Record<ShotId, { label: string; alt: string }>
  pairsWith: readonly string[]
}

const one = (id: LeatherId): Finish => ({ id, name: leathers[id], leathers: [id] })
const COGNAC = one('cognac')
const ESPRESSO = one('espresso')
const BLACK = one('black')
const TAN = one('tan')
const OXBLOOD = one('oxblood')
const FOREST = one('forest')
const CHESTNUT = one('chestnut')
const NAVY = one('navy')
const STONE = one('stone')

const WAIST = { label: 'Waist size', unit: 'in', options: ['30', '32', '34', '36', '38', '40'], hint: 'Choose the size you wear in trousers.' }
const LUGS = { label: 'Lug width', unit: 'mm', options: ['18', '20', '22'], hint: 'Measure the gap between the two arms of the watch case that hold the strap.' }

/**
 * The groups, in order. Each is a box on the homepage and a page of its own. The first piece listed in a group is
 * shown largest there; `cover` is the picture on its box.
 */
export const categories: readonly { id: CategoryId; name: string; line: string; cover: { product: string; finish: string } }[] = [
  { id: 'wallets', name: 'Wallets', line: 'For cards, notes and the coins you still carry.', cover: { product: 'classic-bifold', finish: 'espresso' } },
  { id: 'card-holders', name: 'Card holders', line: 'For the days when a few cards will do.', cover: { product: 'stud-card-case', finish: 'forest' } },
  { id: 'belts', name: 'Belts', line: 'For a suit, for jeans, and one that turns over for both.', cover: { product: 'casual-belt', finish: 'chestnut' } },
  { id: 'watch-straps', name: 'Watch straps', line: 'A change of leather for the watch you already wear.', cover: { product: 'contrast-strap', finish: 'navy' } },
  { id: 'bags', name: 'Bags', line: 'For the desk, the train and two nights away.', cover: { product: 'weekender', finish: 'cognac' } },
  { id: 'travel', name: 'Travel pieces', line: 'For keys, cables, passports and the bathroom shelf.', cover: { product: 'zip-pouch', finish: 'oxblood' } },
]

export const products: readonly Product[] = [
  // Wallets
  {
    id: 'long-wallet',
    name: 'Long Wallet',
    category: 'wallets',
    pricePence: 9500,
    line: 'Notes stay flat. Cards stay in order.',
    description:
      'Tall enough that a note never has to fold. A tab comes round from the back and closes on a single stud, and the wrist strap clips off when you would rather keep it in a coat.',
    details: ['Stepped card slots down one side', 'Full-height note pocket', 'Tab closure with a brass-toned stud', 'Wrist strap on a clip, so it comes off'],
    dimensions: [
      { label: 'Width, closed', value: '95 mm' },
      { label: 'Height', value: '190 mm' },
      { label: 'Depth, empty', value: '20 mm' },
    ],
    outline: { shape: 'case', width: 95, height: 190, radius: 10 },
    finishes: [CHESTNUT, BLACK, OXBLOOD],
    shots: {
      main: { label: 'Closed', alt: '{finish} Long Wallet standing upright, its tab closed on a brass-toned stud and its wrist strap beside it' },
      alt: { label: 'Open', alt: '{finish} Long Wallet opened flat to show stepped card slots and a tall note pocket' },
      detail: { label: 'Stud', alt: 'Close view of the {finish} Long Wallet’s tab, stud and stitching' },
    },
    pairsWith: ['stud-card-case', 'passport-cover', 'dress-belt'],
  },
  {
    id: 'fold-cardholder',
    name: 'Fold Cardholder',
    category: 'card-holders',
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
    id: 'coin-bifold',
    name: 'Coin Bifold',
    category: 'wallets',
    pricePence: 8500,
    line: 'A bifold with a proper place for change.',
    description:
      'Coins ruin a slim wallet, so this one gives them a room of their own. The pocket opens wide enough to see what you have, then closes on a stud and lies flat again.',
    details: ['Coin pocket with a curved flap and stud', 'Card slots facing it', 'Full-length note pocket', 'Stitched all the way round'],
    dimensions: [
      { label: 'Width, closed', value: '112 mm' },
      { label: 'Height', value: '92 mm' },
      { label: 'Depth, empty', value: '18 mm' },
    ],
    outline: { shape: 'case', width: 112, height: 92, radius: 8 },
    finishes: [ESPRESSO, TAN, FOREST],
    shots: {
      main: { label: 'Open', alt: '{finish} Coin Bifold standing open, its coin pocket and card slots facing us and three plain coins in front' },
      alt: { label: 'Closed', alt: '{finish} Coin Bifold closed, seen from the front' },
      detail: { label: 'Coin pocket', alt: 'Close view of the {finish} Coin Bifold’s coin pocket, curved flap and stud' },
    },
    pairsWith: ['classic-bifold', 'casual-belt', 'loop-keyring'],
  },
  {
    id: 'stud-card-case',
    name: 'Stud Card Case',
    category: 'card-holders',
    pricePence: 5900,
    line: 'Two studs and a sloping flap.',
    description:
      'A small case that closes properly. The flap comes across the front and holds with two studs, one above the other, so cards stay put in a pocket, a glovebox or the bottom of a bag.',
    details: ['Folds round a small stack of cards', 'Two brass-toned studs', 'Flap cut on a slope, so it is easy to lift', 'Pressed ZS mark'],
    dimensions: [
      { label: 'Width, closed', value: '100 mm' },
      { label: 'Height', value: '78 mm' },
      { label: 'Depth, empty', value: '14 mm' },
    ],
    outline: { shape: 'case', width: 100, height: 78, radius: 5 },
    finishes: [CHESTNUT, FOREST, BLACK],
    shots: {
      main: { label: 'Closed', alt: '{finish} Stud Card Case standing closed, its sloping flap held by two brass-toned studs' },
      alt: { label: 'Open', alt: '{finish} Stud Card Case open, showing the cards inside' },
      detail: { label: 'Studs', alt: 'Close view of the {finish} Stud Card Case’s two studs and the cut edge of its flap' },
    },
    pairsWith: ['long-wallet', 'fold-cardholder', 'loop-keyring'],
  },
  {
    id: 'zip-organiser',
    name: 'Zip Organiser',
    category: 'wallets',
    pricePence: 10900,
    line: 'Everything for the day, zipped on three sides.',
    description:
      'Bigger than a wallet, smaller than a pouch. Open the zip and it lies flat like a book, with cards on one side, papers on the other and nothing able to fall out in between.',
    details: ['Zip on three sides', 'Card slots and a full-width pocket inside', 'Stitched leather zip pull', 'Tumbled grain that hides small marks'],
    dimensions: [
      { label: 'Width', value: '205 mm' },
      { label: 'Height', value: '115 mm' },
      { label: 'Depth', value: '26 mm' },
    ],
    outline: { shape: 'case', width: 205, height: 115, radius: 16 },
    finishes: [BLACK, OXBLOOD, STONE],
    shots: {
      main: { label: 'Closed', alt: '{finish} Zip Organiser standing on its long edge, brass-toned zip closed around three sides' },
      alt: { label: 'Open', alt: '{finish} Zip Organiser opened like a book to show its card slots and pockets' },
      detail: { label: 'Zip', alt: 'Close view of the {finish} Zip Organiser’s zip turning the corner' },
    },
    pairsWith: ['long-wallet', 'passport-cover', 'hand-carry'],
  },
  {
    id: 'money-clip',
    name: 'Money Clip',
    category: 'card-holders',
    pricePence: 5500,
    line: 'Two cards, a few notes, nothing else.',
    description:
      'For the evenings when a wallet is too much. Cards slide into the front, notes fold once under a sprung clip on the back, and the whole thing sits flat in a front pocket.',
    details: ['Two outer card slots', 'Sprung brass-toned clip on the back', 'Slim enough for a front pocket', 'Pressed ZS mark'],
    dimensions: [
      { label: 'Width', value: '105 mm' },
      { label: 'Height', value: '75 mm' },
      { label: 'Depth, empty', value: '11 mm' },
    ],
    outline: { shape: 'case', width: 105, height: 75, radius: 6 },
    finishes: [COGNAC, BLACK, NAVY],
    shots: {
      main: { label: 'Front', alt: '{finish} Money Clip from the front, one card showing in its outer slot' },
      alt: { label: 'Back', alt: '{finish} Money Clip from the back, its brass-toned clip holding a fold of blank paper' },
      detail: { label: 'Clip', alt: 'Close view of the clip on the back of the {finish} Money Clip' },
    },
    pairsWith: ['fold-cardholder', 'classic-watch-strap', 'dress-belt'],
  },
  // Belts and straps
  {
    id: 'reversible-belt',
    name: 'Reversible Belt',
    category: 'belts',
    pricePence: 8900,
    line: 'Two colours. Turn it over to change.',
    description:
      'Black on one face, a warm brown on the other. Turn the strap over and the second colour is ready, with the same buckle and the same row of stitching.',
    details: ['Two finished faces', 'Brass-toned buckle', 'Wide stitched keeper', 'Five holes, sized from the middle one'],
    dimensions: [
      { label: 'Strap width', value: '34 mm' },
      { label: 'Thickness', value: '4 mm' },
      { label: 'Waist sizes', value: '30 to 40 in' },
    ],
    outline: { shape: 'strap', width: 220, height: 34, radius: 4 },
    finishes: [
      { id: 'black-cognac', name: 'Black and Cognac', leathers: ['black', 'cognac'] },
      { id: 'black-espresso', name: 'Black and Espresso', leathers: ['black', 'espresso'] },
    ],
    sizes: WAIST,
    shots: {
      main: { label: 'Coiled', alt: '{finish} Reversible Belt coiled on its edge, black face outward, with a brass-toned buckle at the front' },
      alt: { label: 'Reversed', alt: '{finish} Reversible Belt with a half turn in the strap, showing both of its colours' },
      detail: { label: 'Buckle', alt: 'Close view of the {finish} Reversible Belt’s buckle, keeper and stitching' },
    },
    pairsWith: ['classic-bifold', 'loop-keyring', 'weekender'],
  },
  {
    id: 'dress-belt',
    name: 'Dress Belt',
    category: 'belts',
    pricePence: 7500,
    line: 'Narrow, smooth and quiet.',
    description:
      'Made to sit under a jacket and not draw attention. The stitching matches the leather, the edge rolls away to almost nothing and the buckle is as slim as it can sensibly be.',
    details: ['Tone-on-tone stitching', 'Slim silver-toned buckle', 'One narrow keeper', 'Five holes, sized from the middle one'],
    dimensions: [
      { label: 'Strap width', value: '30 mm' },
      { label: 'Thickness', value: '3 mm' },
      { label: 'Waist sizes', value: '30 to 40 in' },
    ],
    outline: { shape: 'strap', width: 220, height: 30, radius: 4 },
    finishes: [BLACK, ESPRESSO, OXBLOOD],
    sizes: WAIST,
    shots: {
      main: { label: 'Coiled', alt: '{finish} Dress Belt coiled on its edge, slim silver-toned buckle at the front' },
      alt: { label: 'Both ends', alt: '{finish} Dress Belt, its buckle and its pointed tip laid side by side' },
      detail: { label: 'Buckle', alt: 'Close view of the {finish} Dress Belt’s slim buckle and keeper' },
    },
    pairsWith: ['classic-watch-strap', 'money-clip', 'laptop-briefcase'],
  },
  {
    id: 'casual-belt',
    name: 'Casual Belt',
    category: 'belts',
    pricePence: 7900,
    line: 'Wide, thick and made for denim.',
    description:
      'A heavier strap with bold stitching and a roller buckle that lets the leather run through without catching. Cut thick, so it holds a straight line through wide belt loops.',
    details: ['Brass-toned roller buckle', 'Wide leather keeper', 'Bold pale stitching', 'Five holes, sized from the middle one'],
    dimensions: [
      { label: 'Strap width', value: '38 mm' },
      { label: 'Thickness', value: '4 mm' },
      { label: 'Waist sizes', value: '30 to 40 in' },
    ],
    outline: { shape: 'strap', width: 220, height: 38, radius: 5 },
    finishes: [CHESTNUT, TAN, BLACK],
    sizes: WAIST,
    shots: {
      main: { label: 'Coiled', alt: '{finish} Casual Belt coiled on its edge, brass-toned roller buckle at the front' },
      alt: { label: 'Both ends', alt: '{finish} Casual Belt, its buckle and its rounded tip laid side by side' },
      detail: { label: 'Buckle', alt: 'Close view of the {finish} Casual Belt’s roller buckle and keeper' },
    },
    pairsWith: ['coin-bifold', 'contrast-strap', 'loop-keyring'],
  },
  {
    id: 'classic-watch-strap',
    name: 'Classic Watch Strap',
    category: 'watch-straps',
    pricePence: 4500,
    line: 'Padded at the watch, fine at the buckle.',
    description:
      'A smooth strap for the watch you wear with a collar. It is fullest where it meets the case and thins as it goes, with stitching in the same colour as the leather.',
    details: ['Padded near the case, tapering to the tip', 'Tone-on-tone stitching', 'Silver-toned pin buckle', 'One fixed keeper and one that slides'],
    dimensions: [
      { label: 'At the case', value: '18, 20 or 22 mm' },
      { label: 'Buckle side', value: '75 mm long' },
      { label: 'Hole side', value: '120 mm long' },
    ],
    outline: { shape: 'watch', width: 205, height: 20, radius: 8 },
    finishes: [BLACK, ESPRESSO, COGNAC],
    sizes: LUGS,
    shots: {
      main: { label: 'Pair', alt: '{finish} Classic Watch Strap, both halves together, with a silver-toned buckle' },
      alt: { label: 'Laid flat', alt: '{finish} Classic Watch Strap laid flat from above, showing its taper and holes' },
      detail: { label: 'Buckle', alt: 'Close view of the {finish} Classic Watch Strap’s buckle, keepers and padding' },
    },
    pairsWith: ['dress-belt', 'money-clip', 'contrast-strap'],
  },
  {
    id: 'contrast-strap',
    name: 'Contrast Strap',
    category: 'watch-straps',
    pricePence: 4900,
    line: 'Crocodile-pressed, with stitching you can see.',
    description:
      'Flat, sturdy and a little louder. Pale thread runs against a crocodile-pressed face, with a stitched box at the case end and a warm painted edge all the way round.',
    details: ['Crocodile-pressed face', 'Pale contrast stitching', 'Brass-toned pin buckle', 'Two sturdy keepers'],
    dimensions: [
      { label: 'At the case', value: '18, 20 or 22 mm' },
      { label: 'Buckle side', value: '75 mm long' },
      { label: 'Hole side', value: '120 mm long' },
    ],
    outline: { shape: 'watch', width: 205, height: 20, radius: 8 },
    finishes: [NAVY, TAN, FOREST],
    sizes: LUGS,
    shots: {
      main: { label: 'Fastened', alt: '{finish} Contrast Strap fastened into a loop, standing on its edge' },
      alt: { label: 'Laid flat', alt: '{finish} Contrast Strap laid flat, one half face up and the other turned over' },
      detail: { label: 'Stitching', alt: 'Close view of the {finish} Contrast Strap’s pressed surface and pale stitching' },
    },
    pairsWith: ['casual-belt', 'classic-watch-strap', 'stud-card-case'],
  },
  // Bags
  {
    id: 'embossed-duffle',
    name: 'Embossed Duffle',
    category: 'bags',
    pricePence: 32500,
    line: 'The one people will ask about.',
    description:
      'A framed top, two rolled handles and a crocodile-pressed body that folds in on itself at the ends. It opens to the full width of the bag, so you can see everything you packed.',
    details: ['Rigid framed top that opens full width', 'Rolled smooth leather handles', 'Two closing straps with brass-toned studs', 'Rings at both ends for a shoulder strap'],
    dimensions: [
      { label: 'Length', value: '480 mm' },
      { label: 'Height, to the frame', value: '310 mm' },
      { label: 'Depth', value: '230 mm' },
    ],
    outline: { shape: 'frame', width: 480, height: 310, radius: 20 },
    finishes: [OXBLOOD, BLACK, ESPRESSO],
    shots: {
      main: { label: 'Front', alt: '{finish} Embossed Duffle standing upright, its framed top closed and two rolled handles raised' },
      alt: { label: 'Other side', alt: '{finish} Embossed Duffle turned to show its shape from the other side' },
      detail: { label: 'Frame', alt: 'Close view of the {finish} Embossed Duffle’s frame, handle and crocodile-pressed surface' },
    },
    pairsWith: ['long-wallet', 'travel-wash-bag', 'dress-belt'],
  },
  {
    id: 'weekender',
    name: 'Weekender',
    category: 'bags',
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
  {
    id: 'laptop-briefcase',
    name: 'Laptop Briefcase',
    category: 'bags',
    pricePence: 22500,
    line: 'One lock, one handle, room for the day.',
    description:
      'A structured case that stands up by the desk and stays square. The front flap closes on a single lock, and there is room behind it for a laptop, a notebook and the charger you nearly left behind.',
    details: ['Full-width flap with a brass-toned lock', 'Shaped, padded top handle', 'Slip pocket on the back', 'Leather key cover on a loop round the handle', 'Stands on its own base'],
    dimensions: [
      { label: 'Width', value: '400 mm' },
      { label: 'Height', value: '300 mm' },
      { label: 'Depth', value: '95 mm' },
    ],
    outline: { shape: 'brief', width: 400, height: 300, radius: 22 },
    finishes: [COGNAC, ESPRESSO, BLACK],
    shots: {
      main: { label: 'Front', alt: '{finish} Laptop Briefcase standing upright, its front flap closed with a brass-toned lock' },
      alt: { label: 'Back', alt: '{finish} Laptop Briefcase from behind, showing its slip pocket and stitched side' },
      detail: { label: 'Lock', alt: 'Close view of the {finish} Laptop Briefcase’s lock and stitched flap edge' },
    },
    pairsWith: ['slim-folio', 'dress-belt', 'zip-organiser'],
  },
  {
    id: 'hand-carry',
    name: 'Hand Carry',
    category: 'bags',
    pricePence: 15900,
    line: 'A barrel bag for one night.',
    description:
      'Round ends, a soft tumbled body and two bands that run right the way under it. The handles meet in a wrapped grip, so it is as easy to pick up in a hurry as it is to carry.',
    details: ['Full-length top zip', 'Two bands that run under the bag', 'Handles joined by a wrapped grip', 'Tumbled grain that hides small marks'],
    dimensions: [
      { label: 'Length', value: '420 mm' },
      { label: 'Height, to the zip', value: '214 mm' },
      { label: 'Depth', value: '214 mm' },
    ],
    outline: { shape: 'bag', width: 420, height: 225, radius: 34 },
    finishes: [CHESTNUT, BLACK, FOREST],
    shots: {
      main: { label: 'Front', alt: '{finish} Hand Carry barrel bag, one round end toward us, handles joined at the top' },
      alt: { label: 'End', alt: '{finish} Hand Carry seen from its round end' },
      detail: { label: 'Grip', alt: 'Close view of the {finish} Hand Carry’s wrapped, stitched grip' },
    },
    pairsWith: ['travel-wash-bag', 'zip-organiser', 'casual-belt'],
  },
  {
    id: 'slim-folio',
    name: 'Slim Folio',
    category: 'bags',
    pricePence: 13500,
    line: 'A document case with no metal at all.',
    description:
      'Papers go in flat, the flap folds over and its tongue tucks under a strap. Nothing to click, nothing to scratch a screen, and slim enough to slide inside a bigger bag.',
    details: ['Fits A4 papers or a slim laptop', 'Tuck-under strap closure', 'Cross-pressed grain', 'Painted edges all round'],
    dimensions: [
      { label: 'Width', value: '355 mm' },
      { label: 'Height', value: '255 mm' },
      { label: 'Depth', value: '22 mm' },
    ],
    outline: { shape: 'case', width: 355, height: 255, radius: 8 },
    finishes: [BLACK, NAVY, STONE],
    shots: {
      main: { label: 'Front', alt: '{finish} Slim Folio standing upright, its flap tucked under a leather strap' },
      alt: { label: 'Open', alt: '{finish} Slim Folio lying down with its flap open and the edge of a blank sheet showing' },
      detail: { label: 'Strap', alt: 'Close view of the {finish} Slim Folio’s tongue tucked under its strap' },
    },
    pairsWith: ['laptop-briefcase', 'zip-pouch', 'classic-watch-strap'],
  },
  // Travel and small pieces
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
    id: 'zip-pouch',
    name: 'Zip Pouch',
    category: 'travel',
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
    category: 'travel',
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

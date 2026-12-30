/**
 * The Contact us page. SAMPLE DETAILS: the email address and telephone number
 * are placeholders that belong to nobody (".example" addresses and 07700 900
 * numbers are set aside for this). Replace them, then empty `detailsNotice`.
 *
 * The form is a demonstration. It sends and stores nothing; see
 * src/components/Contact.tsx for where a real one would send from.
 */
export const contact = {
  detailsNotice: 'Sample details. The email address and telephone number are placeholders and will not reach anyone.',
  name: 'ZS Leather Accessories',
  place: ['Leicester', 'United Kingdom'],
  email: 'hello@zsleather.example',
  phone: '07700 900 246',
  hours: ['Monday to Friday', '9am–5pm'],
} as const

export const categories = [
  { id: 'product', name: 'Product question' },
  { id: 'sizing', name: 'Sizing' },
  { id: 'order', name: 'An order' },
  { id: 'other', name: 'Something else' },
] as const
export type EnquiryCategory = (typeof categories)[number]['id']

export interface Question {
  id: string
  question: string
  answer: readonly string[]
}

/** Two groups: advice that will still be true when the shop opens, then answers about this preview. */
export const questions: readonly Question[] = [
  {
    id: 'belt',
    question: 'How do I choose a belt size?',
    answer: [
      'Start with the size you wear in trousers. Every belt here has five holes and is sized from the middle one, so there is room to go tighter or looser on either side.',
      'If you already own a belt that fits, lay it flat and measure from where the leather meets the buckle to the hole you use most. Choose the size nearest to that.',
    ],
  },
  {
    id: 'lugs',
    question: 'How do I find the width of a watch strap?',
    answer: [
      'Measure the gap between the lugs, the short arms on the watch case that hold the strap. Lay a ruler across the inside of the gap and read it in millimetres.',
      'Measure the case and ignore the old strap if you can, because leather squashes and spreads with wear. Many watches take an even number, such as 18, 20 or 22 mm. If you land between two, measure again before you choose.',
    ],
  },
  {
    id: 'colours',
    question: 'What do the colours look like in daylight?',
    answer: [
      'Cognac is a warm orange-brown and Tan is much paler, closer to biscuit. Espresso can pass for black indoors and shows its brown beside a window. Chestnut sits between the two. Oxblood is a deep red, Forest a dark, slightly blue green, Navy close to black until the light catches it, and Stone a pale grey-brown.',
      'The pictures in this preview are computer-rendered samples and every screen shows colour a little differently, so treat them as a guide. Photographs of the real pieces will replace them before the shop opens.',
    ],
  },
  {
    id: 'care',
    question: 'How should I look after leather?',
    answer: [
      'Wipe it now and then with a soft, dry cloth. If it gets wet, blot it and let it dry by itself, away from radiators and strong sun.',
      'A thin coat of leather conditioner once or twice a year keeps it from drying out. Try it somewhere hidden first, as it can darken the colour. Expect small marks and a slight shine where your hands go; that is how leather ages.',
    ],
  },
  {
    id: 'orders',
    question: 'Can I order anything here yet?',
    answer: ['No. This is a preview, so the products and prices are samples. You can fill a bag and walk through a demo checkout, but no payment is taken and nothing is ordered.'],
  },
  {
    id: 'form',
    question: 'Does the form on this page send anything?',
    answer: ['No. It is a demonstration. What you type stays in this page, is not sent or saved, and is cleared when you press the button.'],
  },
  {
    id: 'later',
    question: 'What about delivery, returns and guarantees?',
    answer: ['The answer will be added before the shop opens.'],
  },
]

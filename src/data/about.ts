/**
 * The About us page. PREVIEW COPY: the story below is invented, to show how the
 * page will read. Nothing in it is a record of the real business.
 *
 * To replace it:
 * 1. Rewrite the text here. Each entry in `story` is one passage of the page:
 *    a heading and its paragraphs. The layout copes with one to three paragraphs.
 * 2. Set `notice` to an empty string and the "Preview copy" line disappears.
 * 3. Change the pictures in `aboutPictures`.
 *
 * ZS Leather Accessories chooses and sells its pieces. Do not write anything here
 * that suggests it makes them.
 */
import type { ShotId } from './catalogue'
import { travelScene } from './media'

export interface Scene {
  /** Path from the page, for example './media/about/start-wide.webp'. */
  src: string
  width: number
  height: number
}
export interface AboutPicture {
  /** The product photograph used while there is no scene. */
  still: { product: string; finish: string; shot: ShotId }
  /** Leave out to use the catalogue's own description of the photograph. */
  alt?: string
  /** A full-width scene, for screens from 760px. When present it replaces the still and runs from edge to edge. */
  wide?: Scene
  /** The upright version for phones. Without one, phones get `wide`. */
  tall?: Scene
}

/** Every picture on the page, in the order they appear. Add `wide` and `tall` to an entry to give it a full-width scene. */
export const aboutPictures = {
  opening: { still: { product: 'travel-wash-bag', finish: 'tan', shot: 'detail' } },
  start: { still: { product: 'classic-bifold', finish: 'espresso', shot: 'detail' } },
  everyday: { still: { product: 'loop-keyring', finish: 'tan', shot: 'alt' } },
  /** This is the one that moves gently as it passes. */
  choosing: { still: { product: 'passport-cover', finish: 'forest', shot: 'detail' } },
  detailHandle: { still: { product: 'weekender', finish: 'cognac', shot: 'detail' } },
  detailZip: { still: { product: 'zip-pouch', finish: 'oxblood', shot: 'detail' } },
  closing: {
    still: { product: 'weekender', finish: 'cognac', shot: 'main' },
    alt: 'The Cognac Weekender holdall with a Forest Passport Cover standing beside it, far smaller',
    wide: { src: travelScene('wide'), width: 1800, height: 1012 },
    tall: { src: travelScene('tall'), width: 1000, height: 1250 },
  },
} satisfies Record<string, AboutPicture>

export type AboutPictureId = keyof typeof aboutPictures

export interface Passage {
  title: string
  text: readonly string[]
}

/** The few words the opening film settles on. Preview copy, like the story below. */
export const intro = {
  title: 'It starts at the edge.',
  text: 'We are an independent British retailer of wallets, belts, bags and the small pieces in between. We look closely at how each is finished, and keep only what we would carry ourselves.',
}

export const about = {
  notice: 'Preview copy. This story is a placeholder, written to show how the page will read.',
  /** Two lines, broken where they should break. */
  title: ['Chosen slowly,', 'in Leicester.'],
  lede: 'ZS Leather Accessories is an independent British retailer, run from Leicester by two people who like plain things that work. We do the looking. What reaches the collection is what we would carry ourselves.',
  story: {
    start: {
      title: 'It began with a corner',
      text: [
        'One of us had a wallet that was coming apart at the fold. The other had used the same cardholder for years and could not think of a single complaint about it. We put the two side by side on a kitchen table to work out why.',
        'The answer was at the edge. On the tired one, the layers had been left raw and had begun to part. On the other they had been sealed and painted, and the stitching sat back from the edge by the same small distance all the way round. An edge is where a maker either takes the trouble or hopes you will not look.',
        'Once you have noticed that, you start checking everyone’s. The shop came out of the habit.',
      ],
    },
    everyday: {
      title: 'An ordinary Tuesday',
      text: [
        'Accessories tend to be photographed for the best day of the year. We think more about the other ones: a bank card, a work pass, the front door key, a receipt you mean to deal with, a cable that has found its way to the bottom of the bag again.',
        'That is where the collection starts. Each piece is there because it looks after something we carry most days, and it has to be as easy to use on a wet platform with one hand free as it is at a table.',
      ],
    },
    choosing: {
      title: 'Why the pocket slopes',
      text: [
        'Look at the front of the Passport Cover. A straight pocket would hold a boarding pass perfectly well. This one runs at an angle, so a corner of the pass stays in the open and your thumb finds it while your eyes are on the gate number.',
        'We look for a reason like that in everything we consider. If there is a strap or a stud, we ask what it is for. When nobody can say, we leave the piece where it is.',
      ],
      link: { label: 'See the Passport Cover', href: '#passport-cover' },
    },
    detail: {
      title: 'The dull parts first',
      text: [
        'When a sample arrives we save the front for last. We run the zip back and forth until it stops being interesting. Then we turn to the place where a handle meets the bag, because that is where the weight goes.',
        'Corners come next, since a row of stitching is hardest to keep even where it turns. After that the piece goes into a coat pocket and gets used, which tells us more than another hour at the table would.',
      ],
    },
    philosophy: {
      title: 'If you forget you are carrying it, we chose well.',
      text: ['That is most of what we mean by good design. Something you use every day should be quiet enough to live with and plain enough to sit beside whatever else you own. The leather can do the rest.'],
    },
    future: {
      title: 'A longer shelf, in time',
      text: [
        'We would like the collection to grow, though we are in no hurry about it. A new piece will join when it solves something the others do not. One day we would like a door in Leicester that you can walk through, so you can pick a wallet up and look at the edge for yourself.',
      ],
      link: { label: 'See the collection', href: '#collection' },
    },
  },
} as const satisfies {
  notice: string
  title: readonly string[]
  lede: string
  story: Record<string, Passage & { link?: { label: string; href: string } }>
}

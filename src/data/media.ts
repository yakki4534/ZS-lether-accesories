/** Where the pictures live. Swap files in public/media (same names) to replace photography. */
import type { LeatherId, ShotId } from './catalogue'

export const still = (product: string, finish: string, shot: ShotId, width: 560 | 1100 | 1600) => `./media/stills/${product}/${finish}-${shot}-${width}.webp`
export const stillSet = (product: string, finish: string, shot: ShotId) =>
  // Close-ups are shown largest, so they alone have a third size.
  `${still(product, finish, shot, 560)} 560w, ${still(product, finish, shot, 1100)} 1100w` + (shot === 'detail' ? `, ${still(product, finish, shot, 1600)} 1600w` : '')
export const chip = (leather: LeatherId) => `./media/leather/${leather}.webp`

export type Cut = 'wide' | 'tall'
/** The film's shape. Frames are RGBA so the page colour can change behind the picture; each pack knows its own size and frame count. */
export const film = {
  wide: { width: 1440, height: 810 },
  tall: { width: 750, height: 1334 },
} as const
/** Finishes whose whole film has been shot. The others show their opening and closing pictures instead. */
const FILMED: readonly string[] = ['cognac', 'espresso', 'black']
export const isFilmed = (finish: string) => FILMED.includes(finish)
/** A whole film in one file, made by studio/pack.py. */
export const filmPack = (cut: Cut, finish: string) => `./media/film/${cut}-${finish}.bin`
/** Single sharp pictures: the film's two ends, and two views from the middle for when nothing may move. */
export const filmRest = (cut: Cut, finish: string, which: 'open' | 'edge' | 'fold' | 'close') => `./media/film/${cut}/${finish}-${which}.webp`
export const travelScene = (cut: Cut) => `./media/travel-${cut}.webp`

/** The close-up on the homepage: each surface shot under the same four lights. */
export const LIGHTS = 4
export type GrainId = 'calf' | 'pebble' | 'croc'
export const grains: readonly { id: GrainId; name: string; line: string }[] = [
  { id: 'calf', name: 'Smooth', line: 'Fine pores under a soft wax sheen. The colour is never quite even, and that is the point.' },
  { id: 'pebble', name: 'Tumbled', line: 'Small soft pillows of grain. Marks from a busy week get lost in it.' },
  { id: 'croc', name: 'Crocodile pressed', line: 'A crocodile pattern pressed into leather, broad through the middle and small at the sides.' },
]
export const grainLight = (grain: GrainId, cut: Cut, light: number) => `./media/grain/${grain}-${cut}-${light}.webp`

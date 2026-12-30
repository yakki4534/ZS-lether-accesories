/** Where the pictures live. Swap files in public/media (same names) to replace photography. */
import type { LeatherId, ShotId } from './catalogue'

export const still = (product: string, finish: string, shot: ShotId, width: 560 | 1100) => `./media/stills/${product}/${finish}-${shot}-${width}.webp`
export const stillSet = (product: string, finish: string, shot: ShotId) =>
  `${still(product, finish, shot, 560)} 560w, ${still(product, finish, shot, 1100)} 1100w`
export const chip = (leather: LeatherId) => `./media/leather/${leather}.webp`

export type Cut = 'wide' | 'tall'
/** Film frames are RGBA so the page colour can change behind the picture. */
export const film = {
  wide: { width: 1280, height: 720, frames: 64, hold: 21 },
  tall: { width: 640, height: 1138, frames: 52, hold: 18 },
} as const
/** The opening finish is shot at full density; the others at every second frame. */
export const filmStep = (finish: string) => (finish === 'cognac' ? 1 : 2)
export const filmFrame = (cut: Cut, finish: string, i: number) => `./media/film/${cut}/${finish}/${String(i).padStart(3, '0')}.webp`
export const filmRest = (cut: Cut, finish: string, which: 'open' | 'close') => `./media/film/${cut}/${finish}-${which}.webp`
export const travelScene = (cut: Cut) => `./media/travel-${cut}.webp`

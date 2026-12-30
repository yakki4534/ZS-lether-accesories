import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { getProduct, HERO_ID, products, type ShotId } from '../src/data/catalogue'
import { chip, film, filmFrame, filmRest, filmStep, isFilmed, still, stillFrames, travelScene, type Cut } from '../src/data/media'
import { frameBox } from '../src/lib/film'

const missing = (paths: string[]) => paths.filter((p) => !existsSync(join(import.meta.dirname, '../public', p)))
const cuts: Cut[] = ['wide', 'tall']

describe('every picture the site can ask for exists', () => {
  it('product photographs and leather swatches', () => {
    const shots: ShotId[] = ['main', 'alt', 'detail']
    const want = products.flatMap((p) => p.finishes.flatMap((f) => [...f.leathers.map(chip), ...shots.flatMap((s) => [still(p.id, f.id, s, 560), still(p.id, f.id, s, 1100)]), still(p.id, f.id, 'detail', 1600)]))
    expect(missing(want)).toEqual([])
  })
  it('film frames, resting stills and the closing scene', () => {
    const want = cuts.flatMap((cut) => [
      travelScene(cut),
      ...getProduct(HERO_ID).finishes.flatMap((f) => {
        const frames: string[] = [filmRest(cut, f.id, 'open'), filmRest(cut, f.id, 'close'), filmFrame(cut, f.id, stillFrames[cut].edge), filmFrame(cut, f.id, stillFrames[cut].fold)]
        if (!isFilmed(f.id)) return frames
        frames.push(filmFrame(cut, f.id, film[cut].frames - 1))
        for (let i = 0; i < film[cut].frames; i += filmStep(f.id)) frames.push(filmFrame(cut, f.id, i))
        return frames
      }),
    ])
    expect(missing(want)).toEqual([])
  })
})

describe('film framing', () => {
  it('uses the tall cut on upright screens and the wide cut otherwise', () => {
    expect([[390, 664], [768, 1024], [1024, 768], [844, 390]].map(([w, h]) => frameBox(w!, h!).cut)).toEqual(['tall', 'tall', 'wide', 'wide'])
  })
  it('always covers the stage from edge to edge', () => {
    for (const [w, h] of [[320, 568], [390, 844], [768, 1024], [1024, 768], [1440, 900], [2560, 1080]] as const) {
      const b = frameBox(w, h)
      expect(b.left).toBeLessThanOrEqual(0)
      expect(b.left + b.width).toBeGreaterThanOrEqual(w)
    }
  })
})

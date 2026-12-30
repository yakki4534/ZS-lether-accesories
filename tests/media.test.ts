import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { getProduct, HERO_ID, products, type ShotId } from '../src/data/catalogue'
import { chip, film, filmFrame, filmPack, filmRest, grainLight, grains, isFilmed, LIGHTS, still, stillFrames, travelScene, type Cut } from '../src/data/media'
import { frameBox } from '../src/lib/film'

const missing = (paths: string[]) => paths.filter((p) => !existsSync(join(import.meta.dirname, '../public', p)))
const cuts: Cut[] = ['wide', 'tall']

describe('every picture the site can ask for exists', () => {
  it('product photographs and leather swatches', () => {
    const shots: ShotId[] = ['main', 'alt', 'detail']
    const want = products.flatMap((p) => p.finishes.flatMap((f) => [...f.leathers.map(chip), ...shots.flatMap((s) => [still(p.id, f.id, s, 560), still(p.id, f.id, s, 1100)]), still(p.id, f.id, 'detail', 1600)]))
    expect(missing(want)).toEqual([])
  })
  it('leather close-ups, one for each light', () => {
    expect(missing(cuts.flatMap((cut) => grains.flatMap((g) => Array.from({ length: LIGHTS }, (_, i) => grainLight(g.id, cut, i)))))).toEqual([])
  })
  it('film frames, resting stills and the closing scene', () => {
    const want = cuts.flatMap((cut) => [
      travelScene(cut),
      ...getProduct(HERO_ID).finishes.flatMap((f) => {
        const frames: string[] = [filmRest(cut, f.id, 'open'), filmRest(cut, f.id, 'close'), filmFrame(cut, f.id, stillFrames[cut].edge), filmFrame(cut, f.id, stillFrames[cut].fold)]
        return isFilmed(f.id) ? [...frames, filmPack(cut, f.id)] : frames
      }),
    ])
    expect(missing(want)).toEqual([])
  })
  it('whole films, first and last frames included', () => {
    for (const cut of cuts)
      for (const f of getProduct(HERO_ID).finishes.filter((x) => isFilmed(x.id))) {
        const pack = readFileSync(join(import.meta.dirname, '../public', filmPack(cut, f.id)))
        const list = Array.from({ length: pack.readUInt32LE(0) }, (_, k) => [pack.readUInt32LE(4 + k * 8), pack.readUInt32LE(8 + k * 8)] as const)
        expect(list.map(([i]) => i)).toEqual(expect.arrayContaining([0, film[cut].frames - 1]))
        expect(list.reduce((sum, [, size]) => sum + size, 4 + list.length * 8)).toBe(pack.length)
      }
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

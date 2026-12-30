import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { getProduct, HERO_ID, products, type ShotId } from '../src/data/catalogue'
import { chip, filmPack, filmRest, grainLight, grains, isFilmed, LIGHTS, still, travelScene, type Cut } from '../src/data/media'
import { carry, FILM_END, frameBox, pace, Playhead, type Warp } from '../src/lib/film'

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
        const frames: string[] = [filmRest(cut, f.id, 'open'), filmRest(cut, f.id, 'close'), filmRest(cut, f.id, 'edge'), filmRest(cut, f.id, 'fold')]
        return isFilmed(f.id) ? [...frames, filmPack(cut, f.id)] : frames
      }),
    ])
    expect(missing(want)).toEqual([])
  })
  it('whole films, first and last frames included', () => {
    for (const cut of cuts)
      for (const f of getProduct(HERO_ID).finishes.filter((x) => isFilmed(x.id))) {
        const pack = readFileSync(join(import.meta.dirname, '../public', filmPack(cut, f.id)))
        const list = Array.from({ length: pack.readUInt32LE(0) }, (_, k) => ({ p: pack.readFloatLE(4 + k * 32), size: pack.readUInt32LE(32 + k * 32) }))
        const at = list.map((x) => x.p).sort((x, y) => x - y)
        expect(at[0]).toBe(0)
        expect(at.at(-1)).toBeCloseTo(FILM_END, 5)
        expect(list.reduce((sum, { size }) => sum + size, 4 + list.length * 32)).toBe(pack.length)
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

describe('film movement', () => {
  it('runs from start to finish without ever going back', () => {
    for (const cut of cuts) {
      const at = Array.from({ length: 401 }, (_, i) => pace(cut, i / 400))
      expect(at[0]).toBe(0)
      expect(at.at(-1)).toBeCloseTo(1, 6)
      expect(at.every((p, i) => !i || p > at[i - 1]!)).toBe(true)
    }
  })
  it('carries a frame exactly onto another position', () => {
    const from: Warp = [0.9, 0.2, -0.3, 1.1, 0.05, -0.1]
    const to: Warp = [1.2, -0.1, 0.4, 0.8, -0.2, 0.3]
    const put = ([a, b, c, d, e, f]: Warp, [x, y]: readonly [number, number]) => [a * x + c * y + e, b * x + d * y + f] as const
    const [x, y] = put(carry(from, to), put(from, [0.3, 0.7]))
    const [tx, ty] = put(to, [0.3, 0.7])
    expect(x).toBeCloseTo(tx, 10)
    expect(y).toBeCloseTo(ty, 10)
  })
  it('follows a flick smoothly, takes its time and settles without overshooting', () => {
    for (const ms of [1000 / 60, 1000 / 120]) {
      const head = new Playhead()
      let time = 0
      let last = 0
      while (head.at !== 1 && time < 5000) {
        head.follow(1, ms)
        expect(head.at).toBeGreaterThanOrEqual(last)
        expect(head.at).toBeLessThanOrEqual(1)
        last = head.at
        time += ms
      }
      expect(time).toBeGreaterThan(1400)
      expect(time).toBeLessThan(2600)
    }
  })
})

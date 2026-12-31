/**
 * Browser journeys, run against the built site.
 *   npm run build && npm run preview -- --port 4173
 *   node tests/journey.cjs [group ...]        groups: bag nav stage keys layout still shift
 * Needs Playwright with Chromium on this machine.
 */
const { chromium } = require('playwright')
const URL = process.env.URL || 'http://127.0.0.1:4173/'
const PHONE = { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
const DESK = { viewport: { width: 1440, height: 900 } }
const BOTH = [['phone', PHONE], ['desktop', DESK]].filter(([n]) => !process.env.ONLY || process.env.ONLY === n)
let failed = 0
const check = (group, name, ok, note = '') => {
  if (!ok) failed++
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${group}: ${name}${ok || !note ? '' : ` (${note})`}`)
}
const eq = (group, name, got, want) => check(group, name, JSON.stringify(got) === JSON.stringify(want), `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`)

async function open(browser, options, hash = '', before = null) {
  const ctx = await browser.newContext(options)
  const page = await ctx.newPage()
  if (before) await page.addInitScript(before)
  page.problems = []
  page.on('console', (m) => m.type() === 'error' && page.problems.push(m.text().slice(0, 160)))
  page.on('pageerror', (e) => page.problems.push(`page: ${e.message}`))
  page.on('requestfailed', (r) => r.failure()?.errorText !== 'net::ERR_ABORTED' && page.problems.push(`request: ${r.url()}`))
  page.on('response', (r) => r.status() >= 400 && page.problems.push(`${r.status()}: ${r.url()}`))
  await page.goto(URL + hash)
  await page.waitForSelector('.header')
  page.setDefaultTimeout(6000)
  return page
}
/** Follows an address and waits for the page change to finish. */
const hash = (page, h) => page.evaluate((v) => void (location.hash = v), h).then(() => page.waitForTimeout(700))
const lines = (page) => page.$$eval('.bag .line', (n) => n.map((l) => `${l.querySelector('.line-name').textContent}|${l.querySelector('.line-variant').textContent}|${l.querySelector('.qty .num').textContent}|${l.querySelector('.line-price').textContent}`))
const subtotal = (page) => page.textContent('.bag-total .num')
const closeBag = async (page) => { await page.click('.bag [aria-label="Close bag"]'); await page.waitForFunction(() => !document.querySelector('.bag').open) }
const pick = (page, id, finish) => hash(page, id).then(() => page.locator('.product .swatch', { hasText: finish }).click())
const add = async (page) => { await page.locator('.product-info .btn-dark').click(); await page.waitForSelector('.bag[open]') }
const stageTo = (page, p) => page.evaluate((v) => { const s = document.querySelector('.stage'); scrollTo({ top: (s.offsetHeight - document.querySelector('.stage-pin').offsetHeight) * v, behavior: 'instant' }) }, p)

const groups = {
  async bag(b) {
    const p = await open(b, PHONE)
    await pick(p, 'fold-cardholder', 'Cognac'); await add(p); await closeBag(p); await add(p); await closeBag(p)
    await pick(p, 'classic-bifold', 'Black'); await add(p)
    eq('bag', 'two Cognac cardholders and one Black bifold', await lines(p), ['Fold Cardholder|Cognac|2|£98', 'Classic Bifold|Black|1|£79'])
    eq('bag', 'subtotal £177', await subtotal(p), '£177')
    eq('bag', 'header count 3', await p.textContent('.header-count'), '3')
    await p.locator('.line').first().locator('[aria-label="One fewer"]').click()
    eq('bag', 'one cardholder: £128', await subtotal(p), '£128')
    await p.locator('.line').nth(1).getByText('Remove').click()
    eq('bag', 'bifold removed: £49', await subtotal(p), '£49')
    await closeBag(p)
    await pick(p, 'fold-cardholder', 'Espresso'); await add(p)
    eq('bag', 'Espresso is its own line', (await lines(p)).map((l) => l.split('|')[1]), ['Cognac', 'Espresso'])
    await closeBag(p)
    await pick(p, 'reversible-belt', 'Black and Cognac')
    await p.locator('.product-info .btn-dark').click()
    check('bag', 'belt without a size is refused, with a message', (await p.isVisible('.sizes-error')) && !(await p.evaluate(() => document.querySelector('.bag').open)))
    eq('bag', 'focus moves to the sizes', await p.evaluate(() => document.activeElement.name), 'size')
    await p.locator('.size', { hasText: '32' }).click(); await add(p); await closeBag(p)
    await p.locator('.size', { hasText: '34' }).click(); await add(p)
    eq('bag', 'two belt sizes stay apart', (await lines(p)).slice(2), ['Reversible Belt|Black and Cognac, 32 in|1|£89', 'Reversible Belt|Black and Cognac, 34 in|1|£89'])
    await p.reload(); await p.waitForSelector('.header')
    eq('bag', 'bag survives a reload', await p.textContent('.header-count'), '4')
    await p.click('.header button'); await p.click('.bag a.btn')
    await p.waitForSelector('.checkout')
    eq('bag', 'checkout total', await p.textContent('.checkout .bag-total .num'), '£276')
    eq('bag', 'checkout asks for nothing', await p.locator('.checkout input, .checkout select, .checkout textarea').count(), 0)
    await p.getByText('Complete demo').click()
    check('bag', 'demo completes and empties the bag', (await p.isVisible('.checkout-done')) && (await p.textContent('.header-count')) === '0')
    await p.locator('.checkout-done a').click()
    await p.waitForSelector('.collection')
    check('bag', 'clean way back to the collection', await p.isVisible('.collection'))
    await p.click('.header button')
    check('bag', 'empty bag has a way on', await p.isVisible('.bag-empty a'))
    eq('bag', 'no errors', p.problems, [])
  },
  async nav(b) {
    for (const [name, opt] of BOTH) {
      const p = await open(b, opt)
      await p.locator('.opening-actions .btn').click()
      await p.waitForFunction(() => Math.abs(document.querySelector('.collection').getBoundingClientRect().top) < 90, null, { timeout: 5000 }).catch(() => {})
      check('nav', `${name}: Shop the collection goes straight there`, await p.evaluate(() => Math.abs(document.querySelector('.collection').getBoundingClientRect().top) < 90))
      await p.goBack(); await p.waitForFunction(() => scrollY === 0, null, { timeout: 2000 }).catch(() => {})
      eq('nav', `${name}: Back from the collection returns to the opening`, await p.evaluate(() => scrollY), 0)
      await p.goForward(); await p.waitForTimeout(150)
      const all = await p.locator('.tile').count()
      await p.locator('.filters-kind .filter', { hasText: 'Bags' }).click(); await p.waitForTimeout(600)
      const bags = await p.locator('.tile').count()
      check('nav', `${name}: the filter shows one group of bags`, bags > 0 && bags < all && (await p.locator('.group').count()) === 1)
      await p.waitForTimeout(500)
      await p.evaluate(() => scrollBy({ top: 260, behavior: 'instant' }))
      await p.locator('[data-product="weekender"]').scrollIntoViewIfNeeded(); await p.waitForTimeout(150)
      const before = await p.evaluate(() => scrollY)
      await p.locator('[data-product="weekender"]').click(); await p.waitForSelector('.product')
      eq('nav', `${name}: product opens at the top`, await p.evaluate(() => scrollY), 0)
      check('nav', `${name}: title follows`, (await p.title()).startsWith('Weekender'))
      await p.goBack(); await p.waitForSelector('.product', { state: 'detached' }); await p.waitForTimeout(100)
      const after = await p.evaluate(() => scrollY)
      check('nav', `${name}: Back restores the scroll position`, Math.abs(after - before) < 3, `${before} then ${after}`)
      eq('nav', `${name}: Back keeps the filter`, await p.textContent('.filters-kind .filter[aria-pressed="true"]'), 'Bags')
      eq('nav', `${name}: focus returns to the tile`, await p.evaluate(() => document.activeElement.dataset.product), 'weekender')
      await p.goForward(); await p.waitForSelector('.product'); await p.locator('.product-back').click(); await p.waitForSelector('.product', { state: 'detached' }); await p.waitForTimeout(100)
      check('nav', `${name}: the on-page link returns to the same place`, Math.abs((await p.evaluate(() => scrollY)) - before) < 3)
      await p.getByRole('button', { name: 'All', exact: true }).click(); await p.waitForTimeout(600)
      eq('nav', `${name}: All resets the filter`, await p.locator('.tile').count(), all)
      // one colour across the shop, carried into the product page
      await p.locator('.leathers .swatch', { hasText: 'Black' }).click(); await p.waitForTimeout(600)
      const navy = await p.locator('.tile').count()
      check('nav', `${name}: the colour filter shows only that colour`, navy > 0 && (await p.locator('.tile-finish').allTextContents()).every((t) => t.includes('Black')))
      check('nav', `${name}: the count follows`, (await p.textContent('.filter-count')).startsWith(`${navy} piece`))
      await p.locator('.tile-link').first().click(); await p.waitForSelector('.product')
      check('nav', `${name}: the page opens in that colour`, (await p.evaluate(() => document.querySelector('.product .swatch input:checked').value)).includes('black'))
      await p.goBack(); await p.waitForSelector('.product', { state: 'detached' })
      await p.locator('.leather-any').click(); await p.waitForTimeout(600)
      eq('nav', `${name}: every colour brings them all back`, await p.locator('.tile').count(), all)
      // links straight to one kind of piece
      await p.locator('.footer h2 a', { hasText: 'Belts' }).click(); await p.waitForTimeout(600)
      eq('nav', `${name}: a footer heading opens that group`, [await p.locator('.group').count(), await p.textContent('.group h3')], [1, 'Belts and straps'])
      check('nav', `${name}: and lands on the collection`, await p.evaluate(() => Math.abs(document.querySelector('.collection').getBoundingClientRect().top) < 90))
      await p.getByRole('button', { name: 'All', exact: true }).click(); await p.waitForTimeout(600)
      await p.locator('.footer a', { hasText: 'Zip Pouch' }).click(); await p.waitForSelector('.product'); await p.waitForTimeout(600); await p.click('.header-home'); await p.waitForSelector('.product', { state: 'detached' }); await p.waitForTimeout(100)
      eq('nav', `${name}: the logo goes to the top`, await p.evaluate(() => scrollY), 0)
      eq('nav', `${name}: no errors`, p.problems, [])
      await p.context().close()
    }
    const p = await open(b, DESK, '#nothing-here')
    check('nav', 'an unknown address shows the homepage', await p.isVisible('.stage'))
  },
  async stage(b) {
    for (const [name, opt] of BOTH) {
      const p = await open(b, opt)
      await p.waitForFunction(() => document.querySelector('.film canvas').dataset.ready === 'cognac')
      const state = () => p.evaluate(() => {
        const vis = (e) => getComputedStyle(e).visibility === 'visible'
        const [open, close] = document.querySelectorAll('.film img'); const c = document.querySelector('.film canvas')
        const o = (s) => +getComputedStyle(document.querySelector(s)).opacity
        const L = document.querySelectorAll('.part-line')
        return { shows: vis(c) ? c.dataset.ready : (vis(open) ? open : close).currentSrc, picture: vis(c) || (vis(open) && open.naturalWidth > 0) || (vis(close) && close.naturalWidth > 0), text: [o('.part-open'), +getComputedStyle(L[0]).opacity, +getComputedStyle(L[1]).opacity, o('.stage .buy-foot')] }
      })
      let blank = 0, overlap = 0, n = 0
      // slow forward, flick to the end, hard reverse, jitter
      const path = [...Array(26).keys()].map((i) => i / 25).concat([1, 0.1, 0.95, 0.3, 0.62, 0.05, 1, 0])
      for (const x of path) {
        await stageTo(p, x)
        for (const w of [0, 30, 60]) { await p.waitForTimeout(w); const s = await state(); n++; if (!s.picture) blank++; if (s.text.filter((t) => t > 0.05).length > 1) overlap++ }
      }
      eq('stage', `${name}: a picture is always showing (${n} samples)`, blank, 0)
      eq('stage', `${name}: captions never overlap`, overlap, 0)
      await stageTo(p, 1); await p.waitForTimeout(500)
      await p.locator('.stage .swatch', { hasText: 'Espresso' }).click()
      await p.waitForFunction(() => document.querySelectorAll('.film img')[1].currentSrc.includes('espresso') && document.querySelectorAll('.film img')[1].complete)
      await p.waitForTimeout(300)
      const wrong = []
      for (const x of [0.75, 0.4, 0.15, 0, 0.5, 1]) { await stageTo(p, x); await p.waitForTimeout(350); const s = await state(); if (!s.picture || !s.shows.includes('espresso')) wrong.push(`${x}: ${s.shows}`) }
      eq('stage', `${name}: every view is of the chosen finish`, wrong, [])
      eq('stage', `${name}: finish holds after scrolling back`, await p.evaluate(() => document.querySelector('.stage .swatch input:checked').value), 'espresso')
      await p.locator('.stage .buy-actions .btn').click(); await p.waitForSelector('.bag[open]')
      eq('stage', `${name}: adds the chosen finish`, await lines(p), ['Fold Cardholder|Espresso|1|£49'])
      await closeBag(p)
      await p.locator('.stage .buy-actions .link').click(); await p.waitForSelector('.product')
      eq('stage', `${name}: finish carries to the product page`, await p.evaluate(() => document.querySelector('.product .swatch input:checked').value), 'espresso')
      await p.goBack(); await p.waitForSelector('.product', { state: 'detached' }); await p.waitForTimeout(50)
      check('stage', `${name}: Back returns straight to the settled stage`, (await state()).text[3] > 0.95)
      if (opt === PHONE) {
        await p.setViewportSize({ width: 844, height: 390 }); await p.waitForTimeout(500)
        const s = await state(); check('stage', 'phone: turning the phone keeps a picture', s.picture)
        await p.setViewportSize(PHONE.viewport); await p.waitForTimeout(500)
        check('stage', 'phone: turning it back keeps a picture', (await state()).picture)
      }
      eq('stage', `${name}: no errors`, p.problems, [])
      await p.context().close()
    }
  },
  // Phones close a page that holds too many decoded pictures, so what is held is counted.
  async light(b) {
    const p = await open(b, PHONE, '', () => {
      window.held = { now: 0, peak: 0, snapshots: 0 }
      const make = window.createImageBitmap.bind(window), close = ImageBitmap.prototype.close
      window.createImageBitmap = async (...a) => { const x = await make(...a); held.peak = Math.max(held.peak, ++held.now); return x }
      ImageBitmap.prototype.close = function () { if (this.width) held.now--; close.call(this) }
      const change = document.startViewTransition?.bind(document)
      if (change) document.startViewTransition = (f) => { held.snapshots++; return change(f) }
    })
    await p.waitForSelector('canvas[data-ready]', { state: 'attached' }); const run = await p.evaluate(() => document.querySelector('.stage').offsetHeight - innerHeight)
    for (let i = 1; i <= 20; i++) { await p.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), (run * i) / 20); await p.waitForTimeout(90) }
    const film = await p.evaluate(() => held.peak); check('light', 'the film holds only the frames around the playhead', film > 0 && film <= 14, film)
    const ids = await p.evaluate(() => [...new Set([...document.querySelectorAll('.collection [data-product]')].map((e) => e.dataset.product))])
    check('light', 'the whole collection is there', ids.length >= 21, ids.length)
    for (const id of ids) {
      await p.locator(`.collection a[href="#${id}"]`).first().tap(); await p.waitForSelector('.product h1', { timeout: 5000 })
      if (!(await p.evaluate((i) => location.hash === '#' + i, id))) check('light', `${id} opens`, false)
      if (id === ids[0]) { await p.waitForTimeout(200); eq('light', 'nothing of the film is held behind a product', await p.evaluate(() => held.now), 0) }
      await p.goBack(); await p.waitForSelector('.product', { state: 'detached' })
    }
    await p.waitForTimeout(700)
    eq('light', 'no page-sized snapshots on a phone, and no copy left behind', await p.evaluate(() => [held.snapshots, document.querySelectorAll('body > img').length]), [0, 0])
    eq('light', 'no errors', p.problems, [])
    await p.context().close()
  },
  async keys(b) {
    const p = await open(b, DESK)
    await p.keyboard.press('Tab')
    eq('keys', 'first stop is the skip link', await p.evaluate(() => document.activeElement.className), 'skip')
    const seen = []
    for (let i = 0; i < 10; i++) { await p.keyboard.press('Tab'); seen.push(await p.evaluate(() => (document.activeElement.textContent || document.activeElement.value || '').trim().slice(0, 22))) }
    await p.waitForTimeout(700)
    check('keys', 'tabbing on reaches the settled stage and shows it', await p.evaluate(() => { const f = document.querySelector('.stage .buy-foot'); return scrollY > 400 && (+getComputedStyle(f).opacity > 0.95 || !document.querySelector('.stage').contains(document.activeElement)) }), seen.join(' > '))
    await hash(p, 'fold-cardholder')
    eq('keys', 'product page takes focus at its title', await p.evaluate(() => document.activeElement.id), 'page-title')
    await p.locator('.product .swatch input').first().focus(); await p.keyboard.press('ArrowRight')
    eq('keys', 'arrow keys change the finish', await p.evaluate(() => document.querySelector('.product .swatch input:checked').value), 'espresso')
    await p.locator('.product-info .btn-dark').focus(); await p.keyboard.press('Enter'); await p.waitForSelector('.bag[open]')
    for (let i = 0; i < 14; i++) await p.keyboard.press('Tab')
    check('keys', 'focus stays inside the bag', await p.evaluate(() => { const a = document.activeElement; return a === document.body || !!a.closest('.bag') }))
    await p.keyboard.press('Escape'); await p.waitForFunction(() => !document.querySelector('.bag').open)
    check('keys', 'Escape closes the bag and focus returns to the button', await p.evaluate(() => document.activeElement.matches('.product-info .btn-dark')))
    check('keys', 'page scrolls again within a second of closing', await p.waitForFunction(() => getComputedStyle(document.documentElement).overflowY !== 'hidden', null, { timeout: 1000 }).then(() => true, () => false))
  },
  async layout(b) {
    const sizes = [[320, 568], [390, 844], [430, 932], [844, 390], [700, 900], [768, 1024], [1024, 768], [1440, 900], [1920, 1080]]
    await Promise.all(sizes.map(async ([w, h]) => {
      const phone = w < 500 || h < 500
      const p = await open(b, { viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: phone, hasTouch: phone })
      for (const at of ['', 'fold-cardholder', 'reversible-belt', 'embossed-duffle', 'checkout']) {
        await hash(p, at || 'top')
        const r = await p.evaluate(async () => {
          const main = document.querySelector('main:not([hidden])')
          for (const i of main.querySelectorAll('img')) i.loading = 'eager'
          await Promise.race([Promise.all([...main.querySelectorAll('img')].map((i) => i.decode().catch(() => 0))), new Promise((r) => setTimeout(r, 4000))])
          const small = [...document.querySelectorAll('.header a, .header button, main:not([hidden]) :is(a, button, label), .footer a, .footer button')].filter((e) => e.offsetParent && !e.disabled && !e.closest('[inert]')).filter((e) => { const b = e.getBoundingClientRect(); return b.width && (b.height < 43.5 || b.width < 43.5) }).map((e) => `${e.className || e.textContent.slice(0, 16)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`)
          const noAlt = [...main.querySelectorAll('img:not([alt])')].length
          return { cropped: [...main.querySelectorAll('.gallery-strip .photo')].filter((f) => f.firstElementChild.offsetHeight > f.offsetHeight + 1).length, over: document.documentElement.scrollWidth - innerWidth, broken: [...main.querySelectorAll('img')].filter((i) => i.complete && !i.naturalWidth).map((i) => i.currentSrc.split('/').slice(-2).join('/')), small: [...new Set(small)].slice(0, 4), noAlt }
        })
        check('layout', `${w}x${h} ${at || 'home'}: no sideways scroll, no broken pictures, targets at least 44px`, !r.cropped && r.over <= 0 && !r.broken.length && !r.small.length && !r.noAlt, JSON.stringify(r))
      }
      await p.context().close()
    }))
  },
  async still(b) {
    for (const [name, opt] of BOTH) {
      const p = await open(b, { ...opt, reducedMotion: 'reduce' })
      check('still', `${name}: reduced motion gets the still edition, not the film`, (await p.locator('.stills').count()) === 1 && (await p.locator('.stage').count()) === 0)
      eq('still', `${name}: same words`, await p.$$eval('.still-copy.display-2', (n) => n.map((e) => e.textContent)), ['Follow the edge.', 'Four cards. One fold.'])
      await p.locator('.stills .swatch', { hasText: 'Black' }).click(); await p.locator('.stills .buy-actions .btn').click(); await p.waitForSelector('.bag[open]')
      eq('still', `${name}: same shopping`, await lines(p), ['Fold Cardholder|Black|1|£49'])
      eq('still', `${name}: nothing pinned`, await p.evaluate(() => [...document.querySelectorAll('.stills *')].some((e) => getComputedStyle(e).position === 'sticky')), false)
      eq('still', `${name}: no errors`, p.problems, [])
      await p.context().close()
    }
  },
  async shift(b) {
    for (const [name, opt] of BOTH) for (const at of ['', '#weekender']) {
      const ctx = await b.newContext(opt); const p = await ctx.newPage()
      await p.addInitScript(() => { window.cls = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) window.cls += e.value })).observe({ type: 'layout-shift', buffered: true }) })
      await p.goto(URL + at); await p.waitForTimeout(900)
      const h = await p.evaluate(() => document.documentElement.scrollHeight)
      for (let y = 0; y < h; y += 500) { await p.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), y); await p.waitForTimeout(40) }
      const cls = await p.evaluate(() => window.cls)
      check('shift', `${name} ${at || 'home'}: layout shift ${cls.toFixed(4)} is under 0.02`, cls < 0.02)
      await ctx.close()
    }
  },
}

;(async () => {
  const wanted = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(groups)
  const browser = await chromium.launch()
  for (const g of wanted) await groups[g](browser).catch((e) => check(g, 'ran to the end', false, e.message.split('\n')[0]))
  await browser.close()
  console.log(failed ? `${failed} failed` : 'all passed')
  process.exit(failed ? 1 : 0)
})()

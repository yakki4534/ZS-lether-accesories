/**
 * Browser checks for About us, Contact us and the menu, run against the built site.
 *   npm run build && npm run preview -- --port 4173
 *   node tests/pages.cjs [group ...]          groups: routes menu form faq layout still shift
 * Needs Playwright with Chromium on this machine. URL=... points it somewhere else.
 */
const { chromium } = require('playwright')
const URL = (process.env.URL || 'http://127.0.0.1:4173').replace(/\/$/, '') + '/'
const PHONE = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
const DESK = { viewport: { width: 1440, height: 900 } }
const SITE = 'ZS Leather Accessories'
let failed = 0
const check = (group, name, ok, note = '') => {
  if (!ok) failed++
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${group}: ${name}${ok || !note ? '' : ` (${note})`}`)
}
const eq = (group, name, got, want) => check(group, name, JSON.stringify(got) === JSON.stringify(want), `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`)

async function open(browser, options, hash = '') {
  const ctx = await browser.newContext(options)
  const page = await ctx.newPage()
  page.problems = []
  page.on('console', (m) => m.type() === 'error' && page.problems.push(m.text().slice(0, 160)))
  page.on('pageerror', (e) => page.problems.push(`page: ${e.message}`))
  page.on('requestfailed', (r) => r.failure()?.errorText !== 'net::ERR_ABORTED' && page.problems.push(`request: ${r.url()}`))
  page.on('response', (r) => r.status() >= 400 && page.problems.push(`${r.status()}: ${r.url()}`))
  page.setDefaultTimeout(6000)
  await page.goto(URL + hash)
  await page.waitForSelector('.header')
  return page
}
const focused = (page) => page.evaluate(() => document.activeElement.id || document.activeElement.textContent.trim())
const scrollTop = (page) => page.evaluate(() => Math.round(scrollY))
const place = async (page, y) => { await page.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), y); await page.waitForTimeout(150) }
const arrived = async (page, name, where, id) => {
  await page.waitForSelector(`main#${id}`)
  await page.waitForTimeout(150)
  eq('routes', `${name}: opens at the top, with the title and focus`, [await scrollTop(page), await page.title(), await focused(page)], [0, `${where} · ${SITE}`, 'page-title'])
}
const openMenu = async (page) => { await page.locator('.header-narrow').click(); await page.waitForSelector('.menu[open]') }
const menuShut = (page) => page.waitForFunction(() => !document.querySelector('.menu').open)
/** The page is released just after the dialog closes, so this waits a moment for it. */
const scrolls = (page) => page.waitForFunction(() => getComputedStyle(document.documentElement).overflowY !== 'hidden', null, { timeout: 1000 }).then(() => true, () => false)
const send = (page) => page.getByRole('button', { name: 'Send demo enquiry' }).click()

const groups = {
  async routes(b) {
    const d = await open(b, DESK)
    await place(d, 2600)
    const before = await scrollTop(d)
    await d.locator('.header-nav a', { hasText: 'About' }).click()
    await arrived(d, 'desktop header, About', 'About us', 'about')
    eq('routes', 'the header marks the page you are on', await d.locator('.header-nav [aria-current="page"]').allTextContents(), ['About'])
    await d.locator('.header-nav a', { hasText: 'Contact' }).click()
    await arrived(d, 'desktop header, Contact', 'Contact us', 'contact')
    await d.goBack()
    await arrived(d, 'Back from Contact to About', 'About us', 'about')
    await d.goBack(); await d.waitForSelector('main#about', { state: 'detached' }); await d.waitForTimeout(150)
    check('routes', 'Back again returns to the saved place on the homepage', Math.abs((await scrollTop(d)) - before) < 3, `${before} then ${await scrollTop(d)}`)
    eq('routes', 'and the homepage title', await d.title(), SITE)
    for (const [text, id] of [['About us', 'about'], ['Contact us', 'contact']]) {
      await d.locator('.footer a', { hasText: text }).click()
      await arrived(d, `footer, ${text}`, text, id)
    }
    await d.locator('.header-nav a', { hasText: 'About' }).click(); await d.waitForSelector('main#about')
    await d.getByRole('link', { name: 'See the collection' }).click(); await d.waitForSelector('main#about', { state: 'detached' }); await d.waitForTimeout(200)
    check('routes', 'About leads into the collection', await d.evaluate(() => Math.abs(document.querySelector('.collection').getBoundingClientRect().top) < 100))
    eq('routes', 'the desktop header has no Menu button', await d.locator('.header-narrow').isVisible(), false)
    eq('routes', 'no errors', d.problems, [])
    await d.context().close()
    const r = await open(b, DESK, '#contact')
    eq('routes', 'a direct address opens the page', [await r.title(), await r.isVisible('main#contact')], [`Contact us · ${SITE}`, true])
    await r.context().close()
  },
  async menu(b) {
    const p = await open(b, PHONE)
    const spots = await p.evaluate(() => ['.header-narrow', '.header-home', '.header-bag'].map((q) => { const r = document.querySelector(q).getBoundingClientRect(); return (r.left + r.right) / 2 / innerWidth }))
    check('menu', 'the phone header has Menu on the left, the name in the middle and Bag on the right', spots[0] < 0.25 && Math.abs(spots[1] - 0.5) < 0.03 && spots[2] > 0.75, spots.map((x) => x.toFixed(2)).join())
    await openMenu(p)
    eq('menu', 'four choices', (await p.locator('.menu-list > li > :is(a, button)').allTextContents()).map((t) => t.replace(/ \d.*/, '').trim()), ['Shop', 'About us', 'Contact us', 'Bag'])
    eq('menu', 'every kind sits under Shop', await p.locator('.menu-kinds a').allTextContents(), ['Wallets', 'Card holders', 'Belts', 'Watch straps', 'Bags', 'Travel pieces', 'See everything'])
    await p.waitForTimeout(500)
    check('menu', 'it stands at the left edge, full height, with the page still in sight', await p.evaluate(() => { const r = document.querySelector('.menu').getBoundingClientRect(); return r.left === 0 && r.top === 0 && r.width < innerWidth * 0.9 && r.height >= innerHeight }))
    const kindsTall = () => p.evaluate(() => document.querySelector('.menu-fold').offsetHeight)
    const tall = await kindsTall(); await p.locator('.menu-shop > button').click(); await p.waitForTimeout(500); const folded = await kindsTall()
    await p.locator('.menu-shop > button').click(); await p.waitForTimeout(500)
    check('menu', 'Shop folds away and opens out', tall > 250 && folded === 0 && (await kindsTall()) === tall, `${tall} ${folded}`)
    check('menu', 'the page behind does not scroll', await p.evaluate(() => getComputedStyle(document.documentElement).overflowY === 'hidden'))
    for (let i = 0; i < 14; i++) await p.keyboard.press('Tab')
    check('menu', 'focus stays inside', await p.evaluate(() => document.activeElement === document.body || !!document.activeElement.closest('.menu')))
    await p.keyboard.press('Escape'); await menuShut(p)
    eq('menu', 'Escape closes it and focus returns to Menu', await focused(p), 'Menu')
    check('menu', 'the page scrolls again', await scrolls(p))
    await openMenu(p); await p.locator('.menu').getByRole('button', { name: 'Close' }).click(); await menuShut(p)
    eq('menu', 'Close does the same', await focused(p), 'Menu')
    await openMenu(p); await p.waitForTimeout(450); await p.touchscreen.tap(375, 400); await menuShut(p)
    check('menu', 'so does a press on the page beside it, which does nothing else', (await p.isVisible('main#top')) && (await scrolls(p)))
    await place(p, 1800)
    for (const [text, id] of [['About us', 'about'], ['Contact us', 'contact']]) {
      await openMenu(p); await p.locator('.menu a', { hasText: text }).click(); await menuShut(p)
      await arrived(p, `phone menu, ${text}`, text, id)
    }
    await openMenu(p)
    eq('menu', 'marks the page you are on', await p.locator('.menu [aria-current="page"]').allTextContents(), ['Contact us'])
    await p.goBack(); await menuShut(p); await p.waitForTimeout(700)
    check('menu', 'Back closes it', (await p.isVisible('main#about')) && (await scrolls(p)))
    await openMenu(p); await p.locator('.menu a', { hasText: 'Belts' }).click(); await menuShut(p); await p.waitForSelector('main#shop:not([hidden])'); await p.waitForTimeout(400)
    eq('menu', 'a kind opens its own page', [await p.textContent('.shop h1'), await scrollTop(p), await scrolls(p)], ['Belts', 0, true])
    await openMenu(p); eq('menu', 'and is marked as open', await p.locator('.menu [aria-current="page"]').allTextContents(), ['Belts'])
    await p.keyboard.press('Escape'); await menuShut(p)
    await openMenu(p); await p.locator('.menu-list button', { hasText: 'Bag' }).click(); await p.waitForSelector('.bag[open]'); await menuShut(p)
    check('menu', 'Bag swaps the menu for the bag, still holding the page', await p.evaluate(() => getComputedStyle(document.documentElement).overflowY === 'hidden'))
    await p.keyboard.press('Escape'); await p.waitForFunction(() => !document.querySelector('.bag').open)
    eq('menu', 'closing the bag returns focus to Menu', await focused(p), 'Menu')
    await openMenu(p); await p.setViewportSize({ width: 900, height: 600 }); await menuShut(p)
    check('menu', 'widening the window past 760px closes it', await p.locator('.header-nav a', { hasText: 'About' }).isVisible())
    eq('menu', 'no errors', p.problems, [])
    await p.context().close()
    for (const viewport of [{ width: 320, height: 568 }, { width: 667, height: 375 }]) {
      const s = await open(b, { ...PHONE, viewport }); await openMenu(s); await s.waitForTimeout(700)
      const r = await s.evaluate(() => {
        const m = document.querySelector('.menu')
        const rows = [...m.querySelectorAll('.menu-list a, .menu-list button, .menu-head button')].map((e) => e.getBoundingClientRect())
        m.scrollTo(0, m.scrollHeight); const last = m.querySelector('.menu-list > li:last-child').getBoundingClientRect()
        return { reachable: last.bottom <= innerHeight, over: m.scrollWidth > m.clientWidth, small: rows.filter((q) => q.height < 43.9 || q.width < 43.9).length, off: rows.filter((q) => q.right > m.clientWidth).length }
      })
      eq('menu', `${viewport.width}x${viewport.height}: everything can be reached, targets at least 44px`, r, { reachable: true, over: false, small: 0, off: 0 })
      await s.context().close()
    }
    // The header still takes its colour from what is beneath it.
    const t = await open(b, PHONE); await t.waitForTimeout(300)
    const tone = () => t.evaluate(() => document.querySelector('.header').dataset.tone)
    const tones = [await tone()]
    await place(t, await t.evaluate(() => document.querySelector('.stage').offsetHeight + 200)); tones.push(await tone())
    eq('menu', 'header tone: dark over the film, solid over the page', tones, ['dark', 'solid'])
    await t.context().close()
  },
  async form(b) {
    for (const [name, opt] of [['phone', PHONE], ['desktop', DESK]]) {
      const p = await open(b, opt, '#contact')
      await p.waitForLoadState('networkidle')
      const errors = () => p.locator('.field-error').allTextContents()
      const stored = () => p.evaluate(() => JSON.stringify([{ ...localStorage }, { ...sessionStorage }, document.cookie]))
      const storedBefore = await stored()
      const requests = [], logged = []
      p.on('request', (r) => requests.push(r.url()))
      p.on('console', (m) => logged.push(m.text()))
      check('form', `${name}: says it is a demonstration before the button`, await p.evaluate(() => { const n = document.querySelector('.enquiry-demo'); const btn = document.querySelector('.enquiry [type=submit]'); return /will not be sent/.test(n.textContent) && !!(n.compareDocumentPosition(btn) & Node.DOCUMENT_POSITION_FOLLOWING) }))
      eq('form', `${name}: no errors before it is used`, await errors(), [])
      await send(p); await p.waitForTimeout(100)
      eq('form', `${name}: an empty form marks four fields`, (await errors()).length, 4)
      check('form', `${name}: focus moves to the summary`, await p.evaluate(() => document.activeElement.matches('.enquiry-summary')))
      await p.waitForTimeout(700)
      check('form', `${name}: the summary is in view below the header`, await p.evaluate(() => { const r = document.querySelector('.enquiry-summary').getBoundingClientRect(); return r.top >= document.querySelector('.header').offsetHeight && r.top < innerHeight }))
      eq('form', `${name}: errors are tied to their fields`, await p.$$eval('.field :is(input, select, textarea)', (n) => n.map((e) => e.getAttribute('aria-invalid') === 'true' && (e.getAttribute('aria-describedby') || '').split(' ').every((i) => document.getElementById(i)?.textContent.length > 5))), [true, true, true, true])
      await p.locator('.enquiry-summary a').nth(1).click(); await p.waitForTimeout(700)
      eq('form', `${name}: the summary links to the field`, [await focused(p), await p.evaluate(() => location.hash)], ['enquiry-email', '#contact'])
      check('form', `${name}: and brings its label into view`, await p.evaluate(() => document.querySelector('label[for=enquiry-email]').getBoundingClientRect().top >= document.querySelector('.header').offsetHeight))
      await p.fill('#enquiry-email', 'visitor@')
      check('form', `${name}: a wrong email explains itself as you type`, /after the @/.test((await errors())[1]))
      await p.fill('#enquiry-email', 'visitor@example.com')
      eq('form', `${name}: a corrected field clears`, [(await errors()).length, await p.getAttribute('#enquiry-email', 'aria-invalid')], [3, null])
      await p.fill('#enquiry-name', 'Test Visitor')
      await p.selectOption('#enquiry-category', 'order')
      check('form', `${name}: an order question shows its note and no extra field`, (await p.isVisible('#enquiry-category-hint')) && !(await p.isVisible('#enquiry-piece')))
      await p.selectOption('#enquiry-category', 'product')
      check('form', `${name}: a product question asks which piece`, (await p.locator('#enquiry-piece option').count()) > 8)
      await p.selectOption('#enquiry-category', 'sizing')
      const hint = await p.textContent('#enquiry-piece-hint')
      await p.selectOption('#enquiry-piece', 'reversible-belt')
      check('form', `${name}: sizing points to how the piece is measured`, /own page/.test(hint) && /trousers/.test(await p.textContent('#enquiry-piece-hint')))
      await p.selectOption('#enquiry-piece', '')
      await p.fill('#enquiry-message', 'A question written by an automated check.')
      await send(p); await p.waitForTimeout(100)
      eq('form', `${name}: the extra field is checked too`, await p.locator('.enquiry-summary a').count(), 1)
      await p.selectOption('#enquiry-piece', 'reversible-belt')
      const typed = await p.$$eval('.field :is(input, select, textarea)', (n) => n.every((e) => parseFloat(getComputedStyle(e).fontSize) >= 16 && e.getBoundingClientRect().height >= 44))
      check('form', `${name}: fields are at least 16px type and 44px tall`, typed)
      requests.length = 0
      await p.locator('#enquiry-message').press('Tab'); await p.keyboard.press('Enter')
      await p.waitForSelector('.sent'); await p.waitForTimeout(1300)
      eq('form', `${name}: the confirmation takes focus`, await focused(p), 'sent-title')
      check('form', `${name}: it repeats that nothing was sent, and announces it`, /has not been sent/.test(await p.textContent('.sent')) && /not been sent/.test(await p.textContent('.enquiry [role=status]')))
      check('form', `${name}: it is in view`, await p.evaluate(() => { const r = document.querySelector('#sent-title').getBoundingClientRect(); return r.top > document.querySelector('.header').offsetHeight && r.bottom < innerHeight }))
      eq('form', `${name}: sending made no network request`, requests, [])
      eq('form', `${name}: nothing was written to storage or cookies`, await stored(), storedBefore)
      eq('form', `${name}: nothing was logged`, logged, [])
      eq('form', `${name}: the address did not change`, await p.evaluate(() => location.hash + location.search), '#contact')
      await p.getByRole('button', { name: 'Write another' }).click(); await p.waitForSelector('#enquiry-name'); await p.waitForTimeout(100)
      eq('form', `${name}: writing another starts with empty fields`, [await focused(p), await p.$$eval('.field :is(input, select, textarea)', (n) => n.map((e) => e.value)), (await errors()).length], ['enquiry-name', ['', '', '', ''], 0])
      eq('form', `${name}: no errors`, p.problems, [])
      await p.context().close()
    }
  },
  async faq(b) {
    const p = await open(b, PHONE, '#contact')
    const n = await p.locator('.questions details').count()
    check('faq', `${n} questions, all closed`, n >= 7 && (await p.locator('.questions details[open]').count()) === 0)
    for (let i = 0; i < n; i++) await p.locator('.questions summary').nth(i).click()
    check('faq', 'every one opens to an answer', await p.$$eval('.questions details', (d) => d.every((e) => e.open && e.querySelector('.answer').getBoundingClientRect().height > 20)))
    await p.locator('.questions summary').first().focus(); await p.keyboard.press('Enter')
    eq('faq', 'the keyboard closes one again', await p.locator('.questions details[open]').count(), n - 1)
    check('faq', 'delivery and returns make no promises', /will be added before the shop opens/.test(await p.textContent('#question-later')))
    eq('faq', 'no errors', p.problems, [])
    await p.context().close()
  },
  async layout(b) {
    for (const [w, h] of [[320, 568], [390, 844], [430, 932], [667, 375], [768, 1024], [1024, 768], [1440, 900], [2560, 1300]]) {
      const phone = w < 760
      const p = await open(b, { viewport: { width: w, height: h }, isMobile: phone, hasTouch: phone })
      for (const at of ['about', 'contact']) {
        await p.evaluate((v) => void (location.hash = v), at); await p.waitForSelector(`main#${at}`)
        if (at === 'contact') { await send(p); await p.selectOption('#enquiry-category', 'sizing'); await p.locator('.questions summary').first().click() }
        const r = await p.evaluate(async () => {
          const main = document.querySelector('main:not([hidden])')
          for (const i of main.querySelectorAll('img')) i.loading = 'eager'
          await Promise.race([Promise.all([...main.querySelectorAll('img')].map((i) => i.decode().catch(() => 0))), new Promise((q) => setTimeout(q, 4000))])
          const shown = (e) => e.offsetParent && e.getBoundingClientRect().width
          // Text must stay inside the screen even where the page clips what runs past the edge.
          const cut = [...main.querySelectorAll('h1, h2, h3, p, dd, dt, label, summary, a, button, input, select, textarea')].filter((e) => shown(e) && !e.classList.contains('vh')).filter((e) => { const q = document.createRange(); q.selectNodeContents(e); const t = q.getBoundingClientRect(); return Math.max(e.getBoundingClientRect().right, t.right) > innerWidth + 0.5 || e.getBoundingClientRect().left < -0.5 }).map((e) => e.textContent.trim().slice(0, 24))
          const small = [...document.querySelectorAll('.header a, .header button, main:not([hidden]) :is(a, button, summary, input, select, textarea), .footer a, .footer button')].filter(shown).filter((e) => { const q = e.getBoundingClientRect(); return q.height < 43.5 || q.width < 43.5 }).map((e) => `${e.textContent.slice(0, 16)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`)
          const imgs = [...main.querySelectorAll('img')]
          return { over: Math.max(0, document.documentElement.scrollWidth - innerWidth), cut, small, broken: imgs.filter((i) => i.complete && !i.naturalWidth).length, noAlt: imgs.filter((i) => !i.hasAttribute('alt')).length, stretched: imgs.filter((i) => i.getAttribute('width') === '1100' && Math.max(i.offsetWidth, i.offsetHeight) > 1100 * 1.31).map((i) => i.currentSrc.split('/').slice(-2).join('/')) }
        })
        eq('layout', `${w}x${h} ${at}: no sideways scroll or cut text, targets at least 44px, pictures sound`, r, { over: 0, cut: [], small: [], broken: 0, noAlt: 0, stretched: [] })
      }
      eq('layout', `${w}x${h}: no errors`, p.problems, [])
      await p.context().close()
    }
  },
  async still(b) {
    /** Text or pictures that are hidden, faint or moved while they are wholly on screen. */
    const unsettled = (p) => p.evaluate(() => [...document.querySelectorAll('main:not([hidden]) :is(.settle, .shot img, h1, h2, p)')].filter((e) => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && !e.classList.contains('vh') && +getComputedStyle(e).opacity < 0.99 }).map((e) => e.textContent.slice(0, 24)))
    const p = await open(b, { ...PHONE, reducedMotion: 'reduce' }, '#about')
    eq('still', 'reduced motion: everything on the page is shown and nothing is animated', await p.evaluate(() => [...document.querySelectorAll('.about *')].filter((e) => +getComputedStyle(e).opacity < 1 || getComputedStyle(e).animationName !== 'none' || getComputedStyle(e).transform !== 'none').length), 0)
    await p.evaluate(() => void (location.hash = 'contact')); await p.waitForSelector('main#contact')
    await p.fill('#enquiry-name', 'Test Visitor'); await p.fill('#enquiry-email', 'visitor@example.com'); await p.selectOption('#enquiry-category', 'other'); await p.fill('#enquiry-message', 'An automated check.')
    await send(p); await p.waitForSelector('.sent')
    eq('still', 'reduced motion: the confirmation is there at once', await p.evaluate(() => [...document.querySelectorAll('.sent, .sent *')].filter((e) => +getComputedStyle(e).opacity < 1).length), 0)
    await openMenu(p); await p.waitForTimeout(60)
    eq('still', 'reduced motion: so is the menu', await p.evaluate(() => [...document.querySelectorAll('.menu, .menu-list *')].filter((e) => +getComputedStyle(e).opacity < 1).length), 0)
    await p.context().close()
    for (const [name, opt] of [['phone', PHONE], ['desktop', DESK]]) {
      const q = await open(b, opt, '#about')
      const bad = []
      const h = await q.evaluate(() => document.documentElement.scrollHeight)
      for (let y = 0; y < h; y += 330) { await place(q, y); bad.push(...(await unsettled(q))) }
      eq('still', `${name}, with motion: whatever is wholly on screen is fully shown`, bad, [])
      check('still', `${name}, with motion: the close-up grows as it passes`, await q.evaluate(async () => {
        const i = document.querySelector('[data-passing] img'); const size = async (block) => { i.closest('.shot').scrollIntoView({ block, behavior: 'instant' }); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); return new DOMMatrix(getComputedStyle(i).transform).a }
        const [a, z] = [await size('end'), await size('start')]
        return a >= 1 && z > a && z < 1.1
      }))
      await q.emulateMedia({ media: 'print' })
      eq('still', `${name}: print shows everything`, await q.evaluate(() => [...document.querySelectorAll('.about *')].filter((e) => +getComputedStyle(e).opacity < 1).length), 0)
      await q.context().close()
    }
  },
  async shift(b) {
    for (const [name, opt] of [['phone', PHONE], ['desktop', DESK]]) for (const at of ['#about', '#contact']) {
      const ctx = await b.newContext(opt); const p = await ctx.newPage()
      await p.addInitScript(() => { window.cls = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) window.cls += e.value })).observe({ type: 'layout-shift', buffered: true }) })
      await p.goto(URL + at); await p.waitForTimeout(700)
      const h = await p.evaluate(() => document.documentElement.scrollHeight)
      for (let y = 0; y < h; y += 400) { await p.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), y); await p.waitForTimeout(40) }
      const cls = await p.evaluate(() => window.cls)
      check('shift', `${name} ${at}: layout shift ${cls.toFixed(4)} is under 0.02`, cls < 0.02)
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

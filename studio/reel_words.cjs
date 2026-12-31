// The words and logo for the Reel, each on its own transparent 1080 x 1920 sheet, in the site's own fonts.
// node studio/reel_words.cjs SITE_URL OUT_DIR   (the built site must be running: npm run preview)
const { chromium } = require('playwright')
const [url, out] = process.argv.slice(2)

// Instagram covers roughly the top 250 px, the bottom 400 px and, low down, the right-hand 150 px.
const sheets = {
  open: { ink: 'var(--ivory)', html: '<p class="big">Carry less.<br>Keep close.</p>', top: 1168 },
  edge: { ink: 'var(--ivory)', html: '<p class="big">Follow<br>the edge.</p>', top: 1190 },
  fold: { ink: 'var(--ivory)', html: '<p class="big">Four cards.<br>One fold.</p>', top: 1190 },
  rest: { ink: 'var(--ink)', html: '<i></i><p class="mid">It starts at the edge.</p>', top: 1150 },
  logo: { ink: 'var(--ink)', html: '<div class="logo">LOCKUP</div>', top: 1346 },
}
;(async () => {
  const b = await chromium.launch()
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 })
  await p.goto(url)
  await p.waitForSelector('.header .lockup')
  const lockup = await p.evaluate(() => document.querySelector('.header .lockup').outerHTML)
  await p.evaluate(() => {
    document.body.innerHTML = '<div id="sheet"></div>'
    const s = document.createElement('style')
    s.textContent = `html,body{background:none!important;overflow:hidden!important} #sheet{position:fixed;inset:0;--ivory:#f6f3ed;--ink:#151412}
      #sheet div.at{position:absolute;left:84px;width:900px} #sheet p{margin:0;font-family:Marcellus,serif;font-weight:400;color:inherit}
      .big{font-size:138px;line-height:1.04;letter-spacing:-.016em} .mid{font-size:88px;line-height:1.1;letter-spacing:-.012em}
      #sheet i{display:block;height:3px;width:900px;background:#af9061;margin-bottom:44px} .logo .lockup{zoom:3.3;color:inherit}`
    document.head.append(s)
  })
  for (const [name, { ink, html, top }] of Object.entries(sheets)) {
    await p.evaluate(([h, c, t]) => { document.querySelector('#sheet').innerHTML = `<div class="at" style="top:${t}px;color:${c}">${h}</div>` }, [html.replace('LOCKUP', lockup), ink, top])
    await p.evaluate(() => document.fonts.ready)
    await p.screenshot({ path: `${out}/${name}.png`, omitBackground: true })
  }
  await b.close()
})()

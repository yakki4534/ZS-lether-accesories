import react from '@vitejs/plugin-react'
import { defineConfig, type Plugin } from 'vite'

/** Folds the script and styles into index.html, so the built site is one page plus a media folder that runs from any path. */
const singlePage: Plugin = {
  name: 'single-page',
  enforce: 'post',
  apply: 'build',
  generateBundle(_, bundle) {
    const page = bundle['index.html']
    if (page?.type !== 'asset') return
    let html = String(page.source)
    for (const [name, file] of Object.entries(bundle)) {
      if (file.type === 'chunk') {
        html = html.replace(/<script type="module"[^>]*><\/script>\s*/, '')
        const code = file.code.replaceAll('</script', '<\\/script')
        html = html.replace('</body>', () => `<script type="module">${code}</script>\n  </body>`)
        delete bundle[name]
      } else if (name.endsWith('.css')) {
        const css = String(file.source)
        html = html.replace(/<link rel="stylesheet"[^>]*>/, () => `<style>${css}</style>`)
        delete bundle[name]
      }
    }
    page.source = html
  },
}

export default defineConfig({
  base: './',
  plugins: [react(), singlePage],
  build: { assetsInlineLimit: (file) => (file.endsWith('.woff2') ? true : undefined), modulePreload: false, target: 'es2022' },
})

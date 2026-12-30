/**
 * Serves dist/ the way Render will: same headers, same rewrite rule, read from render.yaml.
 * node tests/serve.mjs [port] [folder]
 */
import { createReadStream, readFileSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join, normalize } from 'node:path'

const root = process.argv[3] ?? new URL('../dist', import.meta.url).pathname
const yaml = readFileSync(new URL('../render.yaml', import.meta.url), 'utf8')
const rules = [...yaml.matchAll(/- path: (\S+)\n\s+name: (\S+)\n\s+value: "?(.*?)"?\n/g)].map(([, path, name, value]) => ({ under: path.replace(/\*$/, ''), name, value }))
const types = { '.html': 'text/html; charset=utf-8', '.webp': 'image/webp', '.png': 'image/png' }
const port = Number(process.argv[2] ?? 4173)

createServer((req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname))
  let file = join(root, path)
  if (!statSync(file, { throwIfNoEntry: false })?.isFile()) file = join(root, 'index.html')
  for (const r of rules) if (path.startsWith(r.under)) res.setHeader(r.name, r.value)
  res.setHeader('Content-Type', types[extname(file)] ?? 'application/octet-stream')
  createReadStream(file).pipe(res)
}).listen(port, '127.0.0.1', () => console.log(`${rules.length} header rules, http://127.0.0.1:${port}`))

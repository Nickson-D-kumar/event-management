// Copies every third-party asset into static/ so the app never loads anything from a CDN.
import { copyFileSync, mkdirSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

const nm = 'node_modules'
const out = (p) => { mkdirSync(join('static', p), { recursive: true }); return join('static', p) }

copyFileSync(`${nm}/htmx.org/dist/htmx.min.js`, join(out('js/vendor'), 'htmx.min.js'))
copyFileSync(`${nm}/alpinejs/dist/cdn.min.js`, join(out('js/vendor'), 'alpine.min.js')) // file name is historical: it is a plain local build
copyFileSync(`${nm}/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2`, join(out('fonts'), 'manrope-latin-wght-normal.woff2'))

// Lucide: only the icons the components use (see ICONS.txt).
const wanted = readFileSync('scripts/ICONS.txt', 'utf8').split(/\s+/).filter(Boolean)
const have = new Set(readdirSync(`${nm}/lucide-static/icons`))
for (const name of wanted) {
  if (!have.has(`${name}.svg`)) throw new Error(`Unknown Lucide icon: ${name}`)
  copyFileSync(`${nm}/lucide-static/icons/${name}.svg`, join(out('icons'), `${name}.svg`))
}
console.log(`Copied htmx, alpine, Manrope and ${wanted.length} Lucide icons into static/.`)

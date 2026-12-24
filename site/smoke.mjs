// Smoke test for the guide site: build it, serve it, open each shaper's page,
// and fail if the console shows an error or any picture doesn't load.
// Run from the repo root: npm run smoke
import { spawn, execSync } from 'node:child_process'
import { chromium } from 'playwright'

const here = new URL('.', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const PORT = 4319
const BASE = `http://localhost:${PORT}/dawngate-research/`

execSync('npm run build', { cwd: here, stdio: 'inherit' })
const server = spawn('npx', ['vite', 'preview', '--port', String(PORT), '--strictPort'], { cwd: here, shell: true })

let failed = false
const fail = msg => { failed = true; console.log('FAIL ' + msg) }
try {
  for (let i = 0; i < 40; i++) {
    try { if ((await fetch(BASE)).ok) break } catch { /* not up yet */ }
    await new Promise(r => setTimeout(r, 250))
  }
  // Playwright's own browser if it's installed, else the Chrome on this machine.
  const browser = await chromium.launch().catch(() => chromium.launch({ channel: 'chrome' }))
  for (const shaper of ['basko', 'petrus', 'salous', 'freia', 'desecrator', 'viridian']) {
    const page = await browser.newPage()
    page.on('console', m => { if (m.type() === 'error' && !m.text().includes('favicon')) fail(`${shaper}: console: ${m.text()}`) })
    page.on('pageerror', e => fail(`${shaper}: page error: ${e.message}`))
    page.on('response', r => { if (r.status() >= 400 && !r.url().includes('favicon')) fail(`${shaper}: ${r.status()} ${r.url()}`) })
    await page.goto(BASE + '#' + shaper, { waitUntil: 'networkidle' })
    const title = await page.textContent('header p')
    if (!title?.toLowerCase().includes(shaper)) fail(`${shaper}: header doesn't name the shaper (${title})`)
    const broken = await page.$$eval('img', imgs => imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src))
    if (broken.length) fail(`${shaper}: pictures not loaded: ${broken.join(', ')}`)
    const routeStops = await page.$$eval('g.pin', l => l.length)
    if (routeStops < 5) fail(`${shaper}: map has only ${routeStops} stops`)
    // hover a camp: the pop-up shows its time to kill
    await page.locator('g.pin').nth(1).hover()
    const pop = await page.textContent('.mappop').catch(() => '')
    if (!pop?.includes('Time to kill')) fail(`${shaper}: camp pop-up missing (${pop})`)
    const cols = await page.$$eval('.lv .h', h => h.length)
    if (cols !== 21) fail(`${shaper}: level chart has ${cols - 1} level columns, not 20`)
    console.log(`${shaper}: ${await page.$$eval('img', i => i.length)} pictures, ${routeStops} route stops`)
    await page.close()
  }
  await browser.close()
} finally {
  // the server may already be gone; a failed kill must not hide the real error
  if (process.platform === 'win32') { try { execSync(`taskkill /pid ${server.pid} /T /F`, { stdio: 'ignore' }) } catch { /* already gone */ } }
  else server.kill()
}
console.log(failed ? 'Smoke test FAILED' : 'Smoke test passed')
process.exit(failed ? 1 : 0)

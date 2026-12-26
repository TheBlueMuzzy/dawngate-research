// Smoke test for the guide site: build it, serve it, open each shaper's page,
// and fail if the console shows an error or any picture doesn't load.
// Run from the repo root: npm run smoke
import { spawn, execSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { chromium } from 'playwright'

const here = new URL('.', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')
const PORT = 4319
const BASE = `http://localhost:${PORT}/dawngate-research/`

execSync('npm run build', { cwd: here, stdio: 'inherit' })
const server = spawn('npx', ['vite', 'preview', '--port', String(PORT), '--strictPort'], { cwd: here, shell: true })

// Every playstyle of the Live Coach must be a tab here with the same six items
const STYLES = JSON.parse(readFileSync(new URL('../tools/live_coach/playstyles.json', import.meta.url), 'utf8'))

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
    await page.click('.ihead button:nth-child(2)')   // Sim's pick (the first such button)
    await page.click('button:text-is("Simple")')
    const tabs = await page.$$eval('.buildtabs button', l => l.map(b => b.textContent))
    if (tabs.join() !== STYLES[shaper].map(s => s.name).join()) fail(`${shaper}: tabs are ${tabs.join()}`)
    for (const s of STYLES[shaper]) {
      await page.click(`.buildtabs button:text-is("${s.name}")`)
      const text = (await page.$$eval('.step', l => l.filter(e => /^(Core|Full build)/.test(e.textContent)).map(e => e.textContent))).join(' ')
      const at = s.full.map(n => text.indexOf(n))
      if (at.some((x, i) => x < 0 || (i && x < at[i - 1]))) fail(`${shaper} ${s.name}: not the coach's six items in order (${text})`)
      if ((await page.textContent('.note')).length < 60) fail(`${shaper} ${s.name}: no text under the build`)
      const bad = await page.$$eval('img', imgs => imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.src))
      if (bad.length) fail(`${shaper} ${s.name}: pictures not loaded: ${bad.join(', ')}`)
      for (const width of [390, 1280]) {
        await page.setViewportSize({ width, height: 800 })
        const over = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)
        if (over > 0) fail(`${shaper} ${s.name}: ${over}px too wide at ${width}`)
        if (process.env.SHOTS && (s.id === 'armor-burst' || shaper === 'viridian')) await page.locator('.band.alt').screenshot({ path: `${process.env.SHOTS}/site_${shaper}_${width}.png` })
      }
    }
    console.log(`${shaper}: ${tabs.length} build tabs, ${await page.$$eval('img', i => i.length)} pictures, ${routeStops} route stops`)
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

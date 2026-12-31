// Writes the pillar's own effects into mod.json: node art/effects.js
// Fields: EffectLayer in the launcher's internal/content/newshaper.go. Metres, seconds, colours 0 to 1.
const fs = require('fs'), path = require('path'), file = path.join(__dirname, '../mod/beryl/mod.json')
const auras = { // the line, the flame's foot, middle and tip. They must stay easy to tell apart (DECIDED: the aura's colour)
  speed: { line: [0.2, 0.55, 1], flame: [[0.12, 0.5, 1], [0.05, 0.36, 1], [0.01, 0.14, 0.9]] },
  heal: { line: [0.42, 1, 0.74], flame: [[0.3, 1, 0.75], [0.12, 0.95, 0.6], [0.03, 0.6, 0.4]] },
  attack: { line: [0.7, 0.32, 1], flame: [[0.62, 0.25, 1], [0.5, 0.12, 1], [0.3, 0.03, 0.85]] },
}
const made = {}, form = 'desecrator_default_ult_zombie_AOE_effect' // any shipped effect with one event: only its form is used
// her carried lines: clear colours, so they stand out from the pillars' pale rings
const crisp = { speed: [0.25, 0.62, 1], heal: [0.2, 0.95, 0.27], attack: [0.72, 0.35, 1] }
const edge = 2 / 0.92 // the ring's picture is this many times its radius wide
for (const [name, c] of Object.entries(auras)) {
  // fainter again (DECIDED 2026-12-31: "too bright on all of them"); over 10 m = her R, where five lie over each other
  const dim = m => (m > 10 ? 0.35 : 0.6), a = (m, ...v) => v.map(x => +(x * dim(m)).toFixed(3))
  for (let m = 5; m <= 14; m++) made['beryl_rune_' + name + '_' + m + 'm'] = { from: form, layers: [
    { picture: 'ring_edge', ground: true, life: [6, 6], size: [m * edge], turn: [0, 1], alpha: a(m, 0.32, 0.24, 0.32), color: [c.line] },
    { picture: 'ring_runes', ground: true, life: [48, 48], size: [m * edge], turn: [0, -1], alpha: a(m, 0.22), color: [c.line] },
  ] }
  // [M] 2026-12-28: "much more faint", and hers "very faint". strong = how much of the first, bright look
  // the auras she carries: a thin line each, at the true reach (W.ownRadius, 10 m), 0.5 m apart so they never touch (DECIDED). Picture: art/ring_thin.py
  ;[10, 9.5, 9].forEach((m, i) => { made['beryl_carry_' + name + '_' + (i + 1)] = { from: form, layers: [
    { picture: 'ring_thin', ground: true, life: [60, 60], size: [+(m * edge).toFixed(3)], alpha: [0.9], color: [crisp[name]] } ] } })
  for (const [kind, strong, few] of [['flames', 0.15, 1], ['own', 0.08, 0.7]]) made['beryl_' + kind + '_' + name] = { from: form, layers: [ // for a ring of 10 m; the script scales it
    { picture: 'flame', light: true, tiles: [4, 4], fps: 16, anyFrame: true, life: [0.9, 1.6], rate: [Math.round(44 * few)], ring: 10, ringWidth: 0.02, at: [0, 0, 1.6],
      size: [1.8, 3.2, 2.9], sizeVary: 0.4, aspect: [1.2], alpha: [0, 0.7 * strong, 0.5 * strong, 0].map(v => +v.toFixed(3)), alphaVary: 0.3, color: c.flame, speed: [0.1, 0.6] },
    { picture: 'spark', light: true, life: [1.2, 2.4], rate: [Math.round(9 * few)], ring: 9.6, ringWidth: 0.12, at: [0, 0, 0.3],
      size: [0.1, 0.34, 0.2, 0], sizeVary: 0.5, alpha: [0, strong, 0.8 * strong, 0].map(v => +v.toFixed(3)), color: [c.line], speed: [0.8, 2.2], dirMin: [-0.3, -0.3, 1], dirMax: [0.3, 0.3, 1] },
  ] }
}
made.beryl_cracks = { from: form, layers: [
  { picture: 'cracks', ground: true, life: [60, 60], size: [14], alpha: [1], sort: 1 },
] }
// the four boosters: where their nozzles end (pillar.py, drawn at 0.95), a jet, a glow and the smoke it kicks up
const jets = [], hot = [], lift = []
for (let i = 0; i < 4; i++) {
  const a = Math.PI / 4 + i * Math.PI / 2, x = Math.cos(a), y = Math.sin(a), r = 2.6, out = [0.8 * x, 0.8 * y, -0.12].map(v => +v.toFixed(3))
  const at = [+(x * r).toFixed(3), +(y * r).toFixed(3), 0.55]
  jets.push({ picture: 'spark', light: true, life: [0.14, 0.28], rate: [55], at, dirMin: out, dirMax: out, speed: [3, 6], size: [1.0, 1.3, 0.5], sizeVary: 0.2,
    alpha: [0.75, 0.55, 0], color: [[0.08, 0.4, 1], [0.35, 0.3, 0.6], [1, 0.34, 0.05]], stretch: 1.5 })
  jets.push({ picture: 'smoke', tiles: [2, 2], anyFrame: true, life: [0.8, 1.5], rate: [5], at: [at[0] * 1.12, at[1] * 1.12, 0.2], dirMin: [x * 0.5 - 0.3, y * 0.5 - 0.3, 0.1], dirMax: [x + 0.3, y + 0.3, 0.5],
    speed: [0.6, 1.6], drag: 1, size: [0.5, 1.3, 1.9], sizeVary: 0.3, alpha: [0, 0.3, 0.16, 0], color: [[0.95, 0.9, 0.85]], turnVary: 1, turn: [0, 0.1] })
}
made.beryl_jets = { from: form, layers: jets }
// gearing up: the same boosters at full power
for (const j of jets) hot.push(j.picture === 'spark'
  ? { ...j, rate: [90], speed: [6, 11], size: [1.3, 1.9, 0.7], alpha: [0.95, 0.75, 0] }
  : { ...j, rate: [12], speed: [1.5, 3.5], size: [0.7, 1.9, 2.8], alpha: [0, 0.45, 0.25, 0] })
made.beryl_jets_hot = { from: form, layers: hot }
// take-off: a push of smoke outwards, and fire and sparks that follow it up
made.beryl_liftoff = { from: form, layers: [
  { picture: 'smoke', burst: true, tiles: [2, 2], anyFrame: true, life: [0.8, 1.6], rate: [30], ring: 2, ringWidth: 0.3, at: [0, 0, 0.5], dirMin: [-1, -1, 0.05], dirMax: [1, 1, 0.35], speed: [4, 9],
    drag: 2.5, size: [1.4, 3.4, 4.4], sizeVary: 0.3, alpha: [0.6, 0.4, 0], color: [[0.86, 0.8, 0.74]], turnVary: 1, turn: [0, 0.12] },
  { picture: 'flame', light: true, for: 0.45, tiles: [4, 4], fps: 24, anyFrame: true, life: [0.25, 0.5], rate: [70], ring: 1.2, ringWidth: 0.6, at: [0, 0, 1.6], dirMin: [-0.05, -0.05, 1], dirMax: [0.05, 0.05, 1], speed: [14, 34],
    size: [2.6, 3.2, 1.2], sizeVary: 0.3, aspect: [1.2], alpha: [0.7, 0.55, 0], color: [[0.3, 0.55, 1], [0.6, 0.45, 0.6], [1, 0.34, 0.05]] },
  { picture: 'spark', light: true, burst: true, life: [0.5, 1.1], rate: [40], ring: 2, ringWidth: 0.4, at: [0, 0, 0.4], dirMin: [-0.6, -0.6, 0.6], dirMax: [0.6, 0.6, 1.6], speed: [6, 16],
    force: [0, 0, -14], drag: 1, size: [0.45, 0.3, 0], sizeVary: 0.4, alpha: [1, 1, 0], color: [[1, 0.75, 0.4]], stretch: 1.5 },
] }
// the landing: a flash of light on the ground, a crown of flames, sparks and dust thrown outwards
made.beryl_landing = { from: form, layers: [
  { picture: 'ring_edge', ground: true, burst: true, life: [0.45, 0.45], size: [4, 11, 14.5, 15.2], alpha: [1, 0.8, 0.35, 0], color: [[0.6, 1, 0.88]] },
  { picture: 'flame', light: true, burst: true, tiles: [4, 4], fps: 22, anyFrame: true, life: [0.35, 0.65], rate: [18], ring: 3.3, ringWidth: 0.1, at: [0, 0, 1.9],
    size: [1.5, 3.4, 2.8], sizeVary: 0.3, aspect: [1.2], alpha: [0.15, 0.55, 0.35, 0], color: [[0.3, 1, 0.9], [0.14, 0.9, 0.7], [0.03, 0.45, 0.4]], speed: [1, 3] },
  { picture: 'spark', light: true, burst: true, life: [0.4, 1.0], rate: [46], ring: 2.5, ringWidth: 0.2, at: [0, 0, 0.5], dirMin: [-1, -1, 0.5], dirMax: [1, 1, 1.4], speed: [5, 12],
    force: [0, 0, -14], drag: 1, size: [0.5, 0.35, 0], sizeVary: 0.4, alpha: [1, 1, 0], color: [[0.7, 1, 0.92]], stretch: 1.5 },
  { picture: 'smoke', burst: true, tiles: [2, 2], anyFrame: true, life: [0.7, 1.4], rate: [22], ring: 3, ringWidth: 0.15, at: [0, 0, 0.6], dirMin: [-1, -1, 0.05], dirMax: [1, 1, 0.4], speed: [2, 5],
    drag: 2.5, size: [1.4, 3, 3.8], sizeVary: 0.3, alpha: [0.55, 0.35, 0], color: [[0.62, 0.55, 0.47]], turnVary: 1, turn: [0, 0.12] },
] }
module.exports = made
if (require.main === module) {
  const own = /^beryl_(rune|flames|own|carry)_|^beryl_(cracks|jets|jets_hot|liftoff|landing)$/
  let s = fs.readFileSync(file, 'utf8').split(String.fromCharCode(10)).filter(l => !own.test((l.match(/^ {6}"(\w+)"/) || [])[1] || ''))
  const at = s.findIndex(l => /^ {4}"effects": \{/.test(l))
  s.splice(at + 1, 0, ...Object.entries(made).map(([k, v]) => '      ' + JSON.stringify(k) + ': ' + JSON.stringify(v) + ','))
  JSON.parse(s.join(String.fromCharCode(10)))
  fs.writeFileSync(file, s.join(String.fromCharCode(10)))
  console.log(Object.keys(made).length, 'effects written')
}

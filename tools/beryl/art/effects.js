// Writes the pillar's own effects into mod.json: node art/effects.js
// Fields: EffectLayer in the launcher's internal/content/newshaper.go. Metres, seconds, colours 0 to 1.
const fs = require('fs'), path = require('path'), file = path.join(__dirname, '../mod/beryl/mod.json')
const auras = { // the line, the flame's foot, middle and tip. They must stay easy to tell apart (DECIDED: the aura's colour)
  speed: { line: [0.2, 0.55, 1], flame: [[0.12, 0.5, 1], [0.05, 0.36, 1], [0.01, 0.14, 0.9]] },
  heal: { line: [0.42, 1, 0.74], flame: [[0.3, 1, 0.75], [0.12, 0.95, 0.6], [0.03, 0.6, 0.4]] },
  attack: { line: [0.7, 0.32, 1], flame: [[0.62, 0.25, 1], [0.5, 0.12, 1], [0.3, 0.03, 0.85]] },
}
const made = {}, form = 'desecrator_default_ult_zombie_AOE_effect' // any shipped effect with one event: only its form is used
const edge = 2 / 0.92 // the ring's picture is this many times its radius wide
for (const [name, c] of Object.entries(auras)) {
  for (let m = 5; m <= 14; m++) made['beryl_rune_' + name + '_' + m + 'm'] = { from: form, layers: [
    { picture: 'ring_edge', ground: true, life: [6, 6], size: [m * edge], turn: [0, 1], alpha: [0.95, 0.75, 0.95], color: [c.line] },
    { picture: 'ring_runes', ground: true, life: [48, 48], size: [m * edge], turn: [0, -1], alpha: [0.8], color: [c.line] },
  ] }
  made['beryl_flames_' + name] = { from: form, layers: [ // for a ring of 10 m; the script scales it
    { picture: 'flame', light: true, tiles: [4, 4], fps: 16, anyFrame: true, life: [0.9, 1.6], rate: [44], ring: 10, ringWidth: 0.02, at: [0, 0, 1.6],
      size: [1.8, 3.2, 2.9], sizeVary: 0.4, aspect: [1.2], alpha: [0, 0.7, 0.5, 0], alphaVary: 0.3, color: c.flame, speed: [0.1, 0.6] },
    { picture: 'spark', light: true, life: [1.2, 2.4], rate: [9], ring: 9.6, ringWidth: 0.12, at: [0, 0, 0.3],
      size: [0.1, 0.34, 0.2, 0], sizeVary: 0.5, alpha: [0, 1, 0.8, 0], color: [c.line], speed: [0.8, 2.2], dirMin: [-0.3, -0.3, 1], dirMax: [0.3, 0.3, 1] },
  ] }
}
made.beryl_cracks = { from: form, layers: [
  { picture: 'cracks', ground: true, life: [60, 60], size: [14], alpha: [1], sort: 1 },
] }
// the four boosters: where their nozzles end (pillar.py, drawn at 0.95), a jet, a glow and the smoke it kicks up
const jets = []
for (let i = 0; i < 4; i++) {
  const a = Math.PI / 4 + i * Math.PI / 2, x = Math.cos(a), y = Math.sin(a), r = 2.6, out = [0.8 * x, 0.8 * y, -0.12].map(v => +v.toFixed(3))
  const at = [+(x * r).toFixed(3), +(y * r).toFixed(3), 0.55]
  jets.push({ picture: 'spark', light: true, life: [0.14, 0.28], rate: [55], at, dirMin: out, dirMax: out, speed: [3, 6], size: [1.0, 1.3, 0.5], sizeVary: 0.2,
    alpha: [0.75, 0.55, 0], color: [[0.08, 0.4, 1], [0.35, 0.3, 0.6], [1, 0.34, 0.05]], stretch: 1.5 })
  jets.push({ picture: 'smoke', tiles: [2, 2], anyFrame: true, life: [0.8, 1.5], rate: [5], at: [at[0] * 1.12, at[1] * 1.12, 0.2], dirMin: [x * 0.5 - 0.3, y * 0.5 - 0.3, 0.1], dirMax: [x + 0.3, y + 0.3, 0.5],
    speed: [0.6, 1.6], drag: 1, size: [0.5, 1.3, 1.9], sizeVary: 0.3, alpha: [0, 0.3, 0.16, 0], color: [[0.95, 0.9, 0.85]], turnVary: 1, turn: [0, 0.1] })
}
made.beryl_jets = { from: form, layers: jets }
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
  const own = /^beryl_(rune|flames)_|^beryl_(cracks|jets|landing)$/
  let s = fs.readFileSync(file, 'utf8').split(String.fromCharCode(10)).filter(l => !own.test((l.match(/^ {6}"(\w+)"/) || [])[1] || ''))
  const at = s.findIndex(l => /^ {4}"effects": \{/.test(l))
  s.splice(at + 1, 0, ...Object.entries(made).map(([k, v]) => '      ' + JSON.stringify(k) + ': ' + JSON.stringify(v) + ','))
  JSON.parse(s.join(String.fromCharCode(10)))
  fs.writeFileSync(file, s.join(String.fromCharCode(10)))
  console.log(Object.keys(made).length, 'effects written')
}

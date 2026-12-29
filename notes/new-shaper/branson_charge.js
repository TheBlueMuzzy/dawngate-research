// Branson at 0 / 30 / 100 charge next to Petrus, Basko, Salous, Cerulean (2026-12-29). W and R deal nothing here (the peers' R is left out too). node notes/new-shaper/branson_charge.js
const { fight, K } = require('./damage_peers.js')
const targetHealth = L => 600 + 75 * L
const peers = { Basko: K.Bruiser.Basko, Salous: K.Bruiser.Salous, Cerulean: K.Bruiser.Cerulean }
const petrus = L => ({ hi: [[75, 100, 125, 150, 175].map((d, i) => d + .03 * (i + 1) * targetHealth(L)), .6, [9, 8, 7, 6, 5]], mid: [[240, 330, 420, 510, 600], 1.8, [14, 13, 12, 11, 10]], lo: [[55, 80, 105, 130, 155], .45, [11, 10, 9, 8, 7]] })
const cases = [['Level 6', 6, { hi: 3, mid: 1, lo: 1 }, 0], ['Level 11', 11, { hi: 5, mid: 2, lo: 1 }, 35], ['Level 18', 18, { hi: 5, mid: 5, lo: 4 }, 80], ['Level 20', 20, { hi: 5, mid: 5, lo: 5 }, 105]]
const now = { e: [60, 95, 130, 165, 200], ep: .5, q: [50, 85, 120, 155, 190], qp: .4, full: .15 }
const bran = (o, c, L) => { const up = 1 + o.full * c / 100, fast = 1 + .5 * (10 + 20 * (L - 1) / 19) * c / 1e4
  return { hi: [o.e.map(v => v * up), o.ep * up, [14, 13, 12, 11, 10].map(v => v / fast)], mid: [o.q.map(v => v * up), o.qp * up, [10, 9, 8, 7, 6].map(v => v / fast)] } }
const D = { e: [90, 140, 195, 245, 300], ep: .9, q: [70, 115, 165, 210, 255], qp: .7, full: .4 }   // built
const sets = { now, D, A: { e: [80, 125, 170, 215, 260], ep: .8, q: [65, 105, 145, 185, 225], qp: .6, full: .5 }, B: { e: [90, 140, 190, 240, 290], ep: .9, q: [70, 115, 160, 205, 250], qp: .7, full: .5 }, C: { e: [100, 155, 210, 265, 320], ep: 1, q: [80, 125, 170, 215, 260], qp: .8, full: .5 } }
module.exports = { bran, sets, cases, petrus, peers }
for (const [name, L, R, P] of cases) {
  const at = k => [5, 10, 30].map(T => fight(k, L, R, P, T)); const rows = { Petrus: at(petrus(L)) }
  for (const n in peers) rows[n] = at(peers[n]); const v = Object.values(rows), avg = [0, 1, 2].map(i => v.reduce((s, r) => s + r[i], 0) / v.length), f = r => r.map(x => x.toFixed(0).padStart(5)).join('')
  console.log(`\n${name}, ${P} Power: 5 / 10 / 30 s`); for (const n in rows) console.log('  ' + n.padEnd(10) + f(rows[n])); console.log('  AVERAGE   ' + f(avg))
  for (const s in sets) for (const c of [0, 30, 100]) { const r = at(bran(sets[s], c, L)); console.log(`  ${s} ${String(c).padStart(3)}`.padEnd(12) + f(r) + '   ' + r.map((x, i) => (100 * x / avg[i]).toFixed(0) + '%').join(' ')) }
}

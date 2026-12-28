// Branson's proposals WITH what charge adds (68% held in fights, measured by free_stats.js): node notes/new-shaper/branson_variants.js
const { fight, K, cases } = require('./damage_peers.js')
const held = .68
const make = (o, L) => { const up = 1 + o.full * held, fast = 1 + .5 * held * o.haste(L) / 100, x = (d, p, c) => [d.map(v => v * up), p * up, c.map(v => v / fast)]
  return { hi: x([60, 95, 130, 165, 200], o.q, [10, 9, 8, 7, 6]), mid: [o.w, o.wp, [o.wc]], lo: x([50, 85, 120, 155, 190], o.e, o.ec) } }
const low = L => 10 + 20 * (L - 1) / 19, E1 = [13, 12, 11, 10, 9], E2 = [14, 13, 12, 11, 10]
const V = {
  first: { full: .3, haste: L => 15 + 25 * (L - 1) / 19, q: .5, e: .5, ec: E1, w: [50, 80, 110, 140, 170], wp: .4, wc: 6, tap: [15, 30, 45, 60, 75], tp: .3 },
  C: { full: .15, haste: low, q: .5, e: .4, ec: E2, w: [40, 60, 80, 100, 120], wp: .3, wc: 10, tap: [10, 20, 30, 40, 50], tp: .2 },
F: { full: .15, haste: low, q: .5, e: .4, ec: E2, w: [40, 65, 90, 115, 140], wp: .4, wc: 6, tap: [0, 0, 0, 0, 0], tp: 0 },
  G: { full: .15, haste: low, q: .5, e: .4, ec: E1, w: [40, 60, 80, 100, 120], wp: .3, wc: 6, tap: [0, 0, 0, 0, 0], tp: 0 },
  H: { full: .15, haste: low, q: .5, e: .4, ec: E1, w: [50, 70, 90, 110, 130], wp: .3, wc: 6, tap: [0, 0, 0, 0, 0], tp: 0 } }
for (const [name, L, R, P] of cases) { const all = T => o => { const k = make(o, L); return fight(k, L, R, P, T) + (Math.floor((T - .01) / 5) + 1) * (R.mid ? o.tap[R.mid - 1] + o.tp * P : 0) }
  const one = (k, T) => { const o = {}; for (const s of ['hi', 'mid', 'lo']) if (k[s] && R[s]) o[s] = k[s]; if (k.passive) o.passive = k.passive; return fight(o, L, R, P, T) }
  const row = (n, f) => console.log('  ' + n.padEnd(10), [5, 10, 30].map(T => f(T).toFixed(0)).join(' '))
  console.log(name, P, 'Power, 5/10/30 s'); for (const g of ['Tank', 'Bruiser']) row(g, T => { const r = Object.values(K[g]).map(k => one(k, T)); return r.reduce((a, b) => a + b, 0) / r.length })
  row('Basko', T => one(K.Bruiser.Basko, T)); for (const k in V) row(k, T => all(T)(V[k])) }

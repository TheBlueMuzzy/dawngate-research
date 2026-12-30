// Branson's Q and E against the bruisers by Muzzy's rule of 2026-12-30: slightly weaker at 0 charge, slightly stronger at 100, E scales best. node notes/new-shaper/branson_rule.js
// Damage of a fight of T seconds, smooth (first cast + T / cooldown), averaged over 5, 10, 30 s; R left out for all; peers = Petrus, Basko, Salous, Cerulean (branson_charge.js)
const { cases, petrus, peers } = require('./branson_charge.js')
const at = (a, r) => a[Math.min(r, a.length) - 1]
const smooth = (k, R, P, T) => ['hi', 'mid', 'lo'].reduce((d, s) => k[s] ? d + (1 + T / at(k[s][2], R[s])) * (at(k[s][0], R[s]) + k[s][1] * P) : d, 0)
const bran = (o, c, L) => { const fast = 1 + .5 * (10 + 20 * (L - 1) / 19) * c / 1e4, e = 1 + o.eFull * c / 100, q = 1 + o.qFull * c / 100
  return { hi: [o.e.map(v => v * e), o.ep * e, o.ecd.map(v => v / fast)], mid: [o.q.map(v => v * q), o.qp * q, o.qcd.map(v => v / fast)] } }
const old = [14, 13, 12, 11, 10], qcd = [10, 9, 8, 7, 6], slowQ = [14, 13, 12, 11, 10]
const sets = {
  'before': { e: [90, 140, 195, 245, 300], ep: .9, eFull: .4, ecd: old, q: [70, 115, 165, 210, 255], qp: .7, qFull: .4, qcd },
  'D': { e: [60, 95, 130, 165, 200], ep: .6, eFull: .6, ecd: [11, 10, 9, 8, 7], q: [65, 100, 135, 170, 205], qp: .55, qFull: .25, qcd },
  'E, built': { e: [70, 105, 140, 175, 210], ep: .65, eFull: .6, ecd: [11, 10, 9, 8, 7], q: [75, 115, 155, 195, 235], qp: .6, qFull: .2, qcd: slowQ },
  'F': { e: [70, 105, 140, 175, 210], ep: .65, eFull: .6, ecd: [10, 9, 8, 7, 6], q: [70, 110, 150, 190, 230], qp: .6, qFull: .2, qcd },
}
for (const n in sets) { console.log('\n' + n); const o = sets[n], hit = c => `E ${(at(o.e, 5) * (1 + o.eFull * c / 100)).toFixed(0)} +${(100 * o.ep * (1 + o.eFull * c / 100)).toFixed(0)}%, Q ${(at(o.q, 5) * (1 + o.qFull * c / 100)).toFixed(0)} +${(100 * o.qp * (1 + o.qFull * c / 100)).toFixed(0)}%`
  console.log('  rank 5 at 0 / 100 charge: ' + hit(0) + '  /  ' + hit(100))
  for (const [name, L, R, P] of cases) { 
    const line = all => [0, 50, 100].map(c => { const r = [5, 10, 30].map(T => smooth(bran(o, c, L), R, P, T) / (all.reduce((s, k) => s + smooth(k, R, P, T), 0) / all.length)); return (100 * r.reduce((a, b) => a + b) / 3).toFixed(0).padStart(4) + '%' }).join('')
    console.log('  ' + name.padEnd(9) + ' all four' + line([petrus(L), ...Object.values(peers)]) + '    without Petrus' + line(Object.values(peers))) } }

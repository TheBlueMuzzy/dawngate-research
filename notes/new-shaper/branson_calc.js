// Branson's proposed numbers next to shipped shapers (2026-12-28): node notes/new-shaper/branson_calc.js [dgsim.log matchrec.txt]
// Damage: one target, everything hits, no R, no Haste, before resistances (as damage_peers.js). With a match's two logs: how fast charge fills by rule.
const { fight, K, cases } = require('./damage_peers.js'), fs = require('fs')
const NOW = { hi: [[60, 95, 130, 165, 200], .4, [22, 21, 20, 19, 18]], mid: [[50, 85, 120, 155, 190], .4, [22, 21, 20, 19, 18]] }   // Q: planted 10 s, then 12-8 s. E only with Q
const NEW = { hi: [[60, 95, 130, 165, 200], .5, [10, 9, 8, 7, 6]], mid: [[50, 80, 110, 140, 170], .4, [6]], lo: [[50, 85, 120, 155, 190], .5, [13, 12, 11, 10, 9]] }   // mid = W's burst, without what it blocked
const tap = { d: [15, 30, 45, 60, 75], p: .3, c: 5 }      // the blow after a swap
const all = (k, L, R, P, T) => fight(k, L, R, P, T) + (k === NEW ? (Math.floor((T - .01) / tap.c) + 1) * (tap.d[Math.max(0, R.mid - 1)] + tap.p * P) : 0)
for (const [name, L, R, P] of [['Level 1, Q', 1, { hi: 1, mid: 0, lo: 0 }, 0], ...cases]) {
  const row = k => [5, 10, 30].map(T => { const o = {}; for (const s of ['hi', 'mid', 'lo']) if (k[s] && R[s]) o[s] = k[s]; if (k.passive) o.passive = k.passive; return (o.hi ? (k === NEW && R.mid ? all(k, L, R, P, T) : fight(o, L, R, P, T)) : 0).toFixed(0).padStart(6) }).join('')
  console.log('\n' + name + ', ' + P + ' Power: 5 / 10 / 30 s'); for (const g of ['Tank', 'Bruiser']) { const r = Object.values(K[g]).map(row).map(x => x.trim().split(/ +/).map(Number)); console.log('  ' + g.padEnd(14) + [0, 1, 2].map(i => (r.reduce((a, x) => a + x[i], 0) / r.length).toFixed(0).padStart(6)).join('')) }
  console.log('  Basko         ' + row(K.Bruiser.Basko)); console.log('  Branson now   ' + row(NOW)); console.log('  Branson new   ' + row(NEW))
}
if (process.argv[3]) {
  const rec = fs.readFileSync(process.argv[3], 'latin1').split('\n').filter(l => /^S\t\d+\t0\t/.test(l)).map(l => l.split('\t')).map(s => [+s[1], +s[8], +s[11], s[3]])
  const log = fs.readFileSync(process.argv[2], 'latin1').split('\n'), hits = []
  for (const l of log) { const m = l.match(/^\s*(\d+) \[\d+\] damage: \S+ branson\.Noun <- \S+ (\S+) ability \S+ inst \S+ desc (\S+): .*?incoming ([-\d.]+),/); if (m && parseInt(m[3], 16) & 0x40) hits.push([+m[1], +m[4], /Minion|Creep/.test(m[2])]) }
  console.log('\n' + hits.length + ' physical hits. Charge when Sentinel is always held, R at 100 from level 6 (all of it spent, Muzzy 2026-12-28), death halves')
  for (const [what, per, few] of [['now: 1.5% of max Health, minions 40%', h => .015 * h, .4], ['1%, minions 25%', h => .01 * h, .25], ['1.5%, minions 25%', h => .015 * h, .25], ['2%, minions 25%', h => .02 * h, .25], ['2.5%, minions 25%', h => .025 * h, .25]]) {
    let c = 0, i = 0, dead = false, ults = [], half = 0, full = 0; const marks = []
    for (const [t, hp, lv, st] of rec) { while (i < hits.length && hits[i][0] <= t) { c = Math.min(100, c + hits[i][1] * (hits[i][2] ? few : 1) / per(hp)); i++ }
      if (st === 'D' && !dead) c /= 2; dead = st === 'D'; if (c >= 50) half++; if (c >= 99) full++; if (lv >= 6 && c >= 100) { ults.push((t / 60000).toFixed(0) + "'"); c = 0 }
      const m = Math.floor(t / 60000); if (marks[m] === undefined) marks[m] = Math.round(c) }
    console.log('  ' + what.padEnd(38), 'by minute', marks.slice(0, 18).join(' '), '| R at 100:', ults.join(' ') || 'never', '| full', (full / rec.length * 100).toFixed(0) + '%') }
}

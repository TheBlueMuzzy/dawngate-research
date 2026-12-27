// Shatter without the half rule: what damage fits? (2026-12-27) node notes/new-shaper/shatter_no_half.js
const { muz, fight, K, cases } = require('./damage_peers.js')
const R = { Kel: [[175,275,375], .7], Flin: [[130,200,270], .6], Raina: [[150,225,300], .7], Kahgen: [[150,225,300], .6] }
const E = { 'now + half rule': [[40,60,80,100,120], .25, .5], 'now, no rule': [[40,60,80,100,120], .25, 1], 'built 40-110 +20%': [[40,55,75,90,110], .2, 1], '35-95 +20%': [[35,50,65,80,95], .2, 1], '30-90 +20%': [[30,45,60,75,90], .2, 1], '40-100 +20%': [[40,55,70,85,100], .2, 1] }
for (const [name, L, rk, P] of cases) {
  const r = L < 11 ? 0 : L < 16 ? 1 : 2, avg = f => { const l = Object.keys(R).map(f); return l.reduce((a, b) => a + b) / l.length }
  console.log(`\n${name}, ${P} Power: 5 s / 10 s / 15 s, 15 s + R, per second over 60 s`)
  const row = (n, f, ult) => console.log('  ' + n.padEnd(18), [f(5), f(10), f(15), f(15) + ult, f(60) / 60].map(x => x.toFixed(0).padStart(6)).join(''))
  row('4 tanks', T => avg(n => fight(K.Tank[n], L, rk, P, T)), avg(n => R[n][0][r] + R[n][1] * P))
  for (const [n, [e, er, share]] of Object.entries(E)) { row(n, T => muz(rk, P, T, { e, er, share }).d, [150,250,350][r] + .7 * P)
    const one = e[rk.mid - 1] + er * P, five = share == 1 ? 5 * one : one * 3; if (L == 18) console.log('      one Shatter', one.toFixed(0), '| five at once', five.toFixed(0), '| drops in 15 s', muz(rk, P, 15).n) }
}

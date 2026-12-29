// What would he own? Four shipped bruisers' suggested six items + a pure tank, and what E and Q would gain from it
const j = JSON.parse(require('fs').readFileSync(__dirname + '/../../data/items.json')); const it = {}
const walk = o => { if (o && typeof o === 'object') { if (typeof o.name === 'string' && o.stats) it[o.name] = o; Object.values(o).forEach(walk) } }; walk(j)
const one = (stat) => Object.values(it).filter(o => Object.keys(o.stats).length === 1 && o.stats[stat] && !(o.passives || []).length).map(o => [o.name, o.cost_total, o.stats[stat], +(o.cost_total / o.stats[stat]).toFixed(2)])
for (const s of ['Health', 'Armor', 'Magic Resistance', 'Power']) console.log('vim per', s, JSON.stringify(one(s)))
const builds = { Basko: 'Glory,Rebirth,Subjugation,Adamance,Faith,Defiance', Petrus: 'Adamance,Stability,Subjugation,Preservation,Passion,Faith', Salous: 'Vengeance,Passion,Betrayal,Adamance,Preservation,Retribution', Freia: 'Adamance,Ambition,Ruin,Betrayal,Rebirth,Defiance', 'pure tank': 'Defiance,Rebirth,Glory,Faith,Subjugation,Stability' }
const E = { h: .06, r: .4, p: .5 }, Q = { h: .04, r: .3, p: .4 }
for (const [n, l] of Object.entries(builds)) for (const k of [3, 6]) {
  const s = { Health: 0, Armor: 0, 'Magic Resistance': 0, Power: 0 }; l.split(',').slice(0, k).forEach(x => { for (const a in s) s[a] += it[x].stats[a] || 0 })
  const r = s.Armor + s['Magic Resistance'], g = (a) => Math.round(a.h * s.Health + a.r * r + a.p * s.Power), only = Math.round(.1 * s.Health + .5 * s.Power)
  console.log(`${n} ${k} items: +${s.Health} Health (total ${1978 + s.Health}), +${s.Armor} Armor, +${s['Magic Resistance']} MR, ${s.Power} Power | now E +${.5 * s.Power} Q +${Math.round(.4 * s.Power)} | mixed E +${g(E)} Q +${g(Q)} | Health only (10%) E +${only}`)
}

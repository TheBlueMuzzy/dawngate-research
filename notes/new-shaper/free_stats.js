// What a kit's free stats would cost in the shop, and what Branson's passive gave in a real match.
// node notes/new-shaper/free_stats.js dgsim.log matchrec.txt     (vim prices: notes/sim2/items_economy.md section 1)
const fs = require('fs'), V = { haste: 30, power: 30, armor: 15, mr: 10, regen: 18 }
const rec = fs.readFileSync(process.argv[3], 'latin1').split('\n').filter(l => /^S\t\d+\t0\t/.test(l)).map(l => l.split('\t')).map(s => [+s[1], +s[8], +s[11], s[3], +s[7]])
console.log('sample', rec[Math.floor(rec.length / 2)], 'time, max Health, level, state, Health')
const hits = []; for (const l of fs.readFileSync(process.argv[2], 'latin1').split('\n')) { const m = l.match(/^\s*(\d+) \[\d+\] damage: \S+ branson\.Noun <- \S+ (\S+) ability \S+ inst \S+ desc (\S+): .*?incoming ([-\d.]+),/); if (m && parseInt(m[3], 16) & 0x40) hits.push([+m[1], +m[4], /Minion|Creep/.test(m[2])]) }
const last = [0, 0, 0]
let c = 0, i = 0, dead = false, n = 0, sum = 0, miss = 0, fight = 0, fc = 0, fm = 0
for (const [t, max, lv, st, hp] of rec) {
  while (i < hits.length && hits[i][0] <= t) { c = Math.min(100, c + hits[i][1] * (hits[i][2] ? .4 : 1) / (.015 * max)); last[0] = t; i++ }
  if (st === 'D' && !dead) c /= 2; dead = st === 'D'; if (lv >= 6 && c >= 100) c = 0
  if (dead) continue; const m = Math.max(0, 1 - hp / max); n++; sum += c / 100; miss += m * c / 100
  if (t - last[0] < 5000) { fight++; fc += c / 100; fm += m * c / 100 } }
const C = sum / n, M = miss / n, FC = fc / fight, FM = fm / fight
console.log(`charge while alive ${(C * 100).toFixed(0)}%, in fights ${(FC * 100).toFixed(0)}%; charge x missing Health ${(M * 100).toFixed(1)}%, in fights ${(FM * 100).toFixed(1)}%`)
const hpAt = L => 515 + 77 * L
for (const [name, h, r] of [['now', () => 30, 0], ['first proposal', L => 15 + 25 * (L - 1) / 19, .06], ['new', L => 10 + 20 * (L - 1) / 19, .03]]) for (const L of [1, 6, 11, 20]) {
  const H = h(L) * V.haste, R = r * hpAt(L) * V.regen
  console.log(name.padEnd(15), 'level', String(L).padStart(2), `Haste ${h(L).toFixed(0)} = ${H.toFixed(0)}; regen at half Health, full charge ${(r * hpAt(L) / 2).toFixed(0)} per 5 s = ${(R / 2).toFixed(0)}; together ${(H + R / 2).toFixed(0)}; average over the match ${(H * C + R * M).toFixed(0)}, in fights ${(H * FC + R * FM).toFixed(0)}`) }
const peers = { 'Nissa W 15/20/25/30/35 Haste, always': [15, 35, V.haste, 1], 'Raina W 9/13/17/21/25 Armor + MR, always': [9, 25, 25, 1], 'Zeri W 8/12/16/20/24 Power, always': [8, 24, V.power, 1], 'Salous W 20/30/40/50/60 Haste, 4 s of 11-7': [20, 60, V.haste, [4 / 11, 4 / 7]], 'Voluc E 20/30/40/50/60 Haste (all stacks), 4 s of 10-8': [20, 60, V.haste, [.4, .5]], 'Cerulean W 20/30/40/50/60 Armor + MR, 4 s of 15 (without the tail)': [20, 60, 25, 4 / 15], 'Freia passive 5.3 +0.3 a level x 6 stacks, level 1 / 20': [5.6 * 6, 11.3 * 6, V.haste, 1], 'Renzo passive 12 +2 a level Armor, level 1 / 20': [14, 52, V.armor, 1] }
for (const [k, [a, b, v, up]] of Object.entries(peers)) { const u = [].concat(up, up); console.log(k.padEnd(68), 'while on', a * v, '->', (b * v).toFixed(0), '| average', (a * v * u[0]).toFixed(0), '->', (b * v * u[1]).toFixed(0)) }

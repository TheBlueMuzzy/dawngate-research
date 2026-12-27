// Muzilius's damage next to other shapers' (2026-12-27). node notes/new-shaper/damage_peers.js
// One target, everything hits, no Haste, no items but the stated Power, before Armor / Magic Resistance, no R.
// Numbers: data/shapers_*.json + the game's scripts. [damage by rank, Power ratio, cooldown by rank, hits]
const K = {
  Tank: {
    Kel: { hi: [[100,140,180,220,260], .6, [12,11,10,9,8]], mid: [[60,100,140,180,220], .4, [9]], lo: [[60,95,130,165,200], .6, [7]] },
    Flin: { hi: [[60,105,150,195,240], .5, [9,8.5,8,7.5,7]], mid: [[60,100,140,180,220], .6, [11,10,9,8,7]], lo: [[55,90,125,160,195], .4, [11,10,9,8,7]] },
    Raina: { hi: [[65,100,135,170,205], .5, [9,8,7,6,5]], mid: [[50,85,120,155,190], .4, [12,11,10,9,8]] },
    Kahgen: { hi: [[60,95,130,165,200], .7, [3]], mid: [[75,115,155,195,235], .55, [14,13,12,11,10]] },  // 2 sand stacks on average
    Desecrator: { hi: [[90,140,190,240,290], .8, [13,12.5,12,11.5,11]], mid: [[75,115,155,195,235], .7, [12]], passive: L => [15 + 3 * L, .5, 5] },
  },
  Support: {
    Renzo: { hi: [[80,130,180,230,280], .7, [8,7,6,5,4]], mid: [[50,85,120,155,190], .5, [13,12,11,10,9]] },
    Dibs: { hi: [[60,100,140,180,220], .5, [6,5.5,5,4.5,4]], mid: [[75,125,175,225,275], .6, [13,12,11,10,9]] },
    Marah: { hi: [[80,110,140,170,200], .75, [8]], mid: [[60,100,140,180,220], .5, [12]] },
  },
  Bruiser: {
    Cerulean: { hi: [[81,135,189,243,297], .74, [9,8,7,6,5]], mid: [[70,115,160,205,250], .6, [12]] },
    Basko: { hi: [[45,65,85,105,125], .4, [3]], mid: [[100,150,200,250,300], 1, [10]], lo: [[48,80,108,140,168], .7, [14,13,12,11,10]] },
    Salous: { hi: [[100,130,160,190,220], .8, [11,10,9,8,7]], mid: [[50,85,120,155,190], .5, [12,11,10,9,8]] },
  },
  Mage: {
    Amarynth: { hi: [[50,95,140,185,230], .7, [10,9,8,7,6]], mid: [[65,115,165,215,265], .75, [13,12,11,10,9]], lo: [[65,110,155,200,245], .6, [18,16,14,12,10]] },
    KingOfMasks: { hi: [[75,135,195,255,315], 1.05, [11,10,9,8,7]], mid: [[55,90,125,160,195], .5, [11,10,9,8,7]] },
  },
}
const AA = { // base, per level, Power ratio, seconds, speed growth
  Tank: [61, 2.85, .8, 1.5, .024], Renzo: [58, 2.7, .8, 1.5, .026], Dibs: [53, 2.7, .2, 1.5, .02], Marah: [63, 2.7, 1, 1.5, .03], Bruiser: [59, 2.4, 1, 1.5, .031], Mage: [54, 2.8, .2, 1.5, .016] }
const at = (a, r) => a[Math.min(r, a.length) - 1]
const cases = [['Level 6', 6, { hi: 3, mid: 1, lo: 1 }, 0], ['Level 11', 11, { hi: 5, mid: 2, lo: 1 }, 20], ['Level 18', 18, { hi: 5, mid: 5, lo: 4 }, 40], ['Level 18, 150 Power', 18, { hi: 5, mid: 5, lo: 4 }, 150]]
const basics = (s, L, P) => (s[0] + s[1] * (L - 1) + s[2] * P) / s[3] * (1 + s[4] * (L - 1))
const fight = (k, L, R, P, T) => { let d = 0
  for (const s of ['hi', 'mid', 'lo']) if (k[s]) { const c = at(k[s][2], R[s]); d += (Math.floor((T - .01) / c) + 1) * (at(k[s][0], R[s]) + k[s][1] * P) }
  if (k.passive) { const [b, r, c] = k.passive(L); d += (Math.floor((T - .01) / c) + 1) * (b + r * P) }
  return d }
// him: drop, blow it up as soon as it lands, next one; the same spot is free again
const MUZ = { q: [30,45,60,75,90], qr: .15, e: [40,60,80,100,120], er: .25, refill: [10,9,8,7,6], held: [2,2,3,4,5], wait: 1.5, land: .56, again: 3, share: .5 }
const muz = (R, P, T, o = {}) => { const m = { ...MUZ, ...o }; let have = at(m.held, R.hi), next = null, last = -9, d = 0, free = 0, n = 0; const boom = []
  for (let t = 0; t < T; t = +(t + .02).toFixed(2)) {
    if (have < at(m.held, R.hi) && next === null) next = t + at(m.refill, R.hi)
    if (next !== null && t >= next) { have++; next = null }
    if (have && t >= free) { have--; free = t + m.wait; boom.push(t + m.land); n++ }
    if (boom.length && t >= boom[0]) { boom.shift(); d += at(m.q, R.hi) + m.qr * P + (at(m.e, R.mid) + m.er * P) * (t - last < m.again ? m.share : 1); last = t }
  } return { d, n } }
module.exports = { muz, fight, K, cases }
if (require.main === module) for (const [name, L, R, P] of cases) {
  console.log('\n' + name + ', ' + P + ' Power: damage by abilities in 5 s / 10 s, per second over 60 s | basics per second')
  for (const [g, list] of Object.entries(K)) { const all = Object.entries(list).map(([n, k]) => [n, fight(k, L, R, P, 5), fight(k, L, R, P, 10), fight(k, L, R, P, 60) / 60, basics(AA[n] || AA[g], L, P)])
    for (const a of all) console.log('  ' + g.padEnd(8), a[0].padEnd(12), ...a.slice(1).map(x => x.toFixed(0).padStart(6)))
    console.log('  ' + g.padEnd(8), 'AVERAGE'.padEnd(12), ...[1, 2, 3, 4].map(i => (all.reduce((s, a) => s + a[i], 0) / all.length).toFixed(0).padStart(6))) }
  const row = o => [5, 10].map(T => muz(R, P, T, o).d).concat(muz(R, P, 60, o).d / 60)
  console.log('  Muzilius as now         ', ...row({}).map(x => x.toFixed(0).padStart(6)), basics(AA.Tank, L, P).toFixed(0).padStart(6))
  console.log('  Muzilius no half rule   ', ...row({ share: 1 }).map(x => x.toFixed(0).padStart(6)))
}

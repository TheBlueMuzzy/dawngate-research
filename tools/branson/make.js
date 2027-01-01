// Makes Branson's mod.json and his stand-in shields: node tools/branson/make.js
// Colours, texts, effects and base stats are here; the kit's numbers are at the top of each file in mod/branson/scripts.
const fs = require('fs'), path = require('path'), zlib = require('zlib')
const mod = path.join(__dirname, 'mod/branson'), art = path.join(mod, 'art'), beryl = path.join(__dirname, '../beryl/mod/beryl/art')
const ORANGE = [1, 0.5, 0.1], PURPLE = [0.66, 0.28, 1], KINDS = { sentinel: ORANGE, sanctum: PURPLE }

// ---- a PNG from a function of x, y ----
const crcTable = [...Array(256)].map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0 })
const crc = b => { let c = 0xffffffff; for (const x of b) c = crcTable[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0 }
function png(file, size, at) {
  const raw = Buffer.alloc(size * (size * 4 + 1))
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) at(x / size, y / size).forEach((v, i) => { raw[y * (size * 4 + 1) + 1 + x * 4 + i] = Math.max(0, Math.min(255, Math.round(v * 255))) })
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(8 + d.length + 4); o.writeUInt32BE(d.length, 0); b.copy(o, 4); o.writeUInt32BE(crc(b), 8 + d.length); return o }
  const head = Buffer.alloc(13); head.writeUInt32BE(size, 0); head.writeUInt32BE(size, 4); head[8] = 8; head[9] = 6
  fs.writeFileSync(path.join(art, file), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]))
}

// ---- the stand-in shield: a closed drum standing on its edge, its face along x. The real ones are being modelled ----
const turn = (v, t) => { const [a, b, c] = t.map(k => v[k]), u = [0, 1, 2].map(i => b[i] - a[i]), w = [0, 1, 2].map(i => c[i] - a[i]); return (u[1] * w[2] - u[2] * w[1]) * a[3] + (u[2] * w[0] - u[0] * w[2]) * a[4] + (u[0] * w[1] - u[1] * w[0]) * a[5] }
function shield() {
  const V = [], T = [], N = 32
  // the outline, turned around the x axis: x, radius
  const line = [[0.42, 0], [0.42, 0.35], [0.3, 0.45], [0.3, 1.05], [0.36, 1.12], [0.36, 1.35], [0.2, 1.45], [-0.2, 1.45], [-0.36, 1.35], [-0.36, 1.12], [-0.3, 1.05], [-0.3, 0]]
  for (let s = 0; s + 1 < line.length; s++) {
    const [xa, ra] = line[s], [xb, rb] = line[s + 1], dl = Math.hypot(xb - xa, rb - ra), nx = (rb - ra) / dl, nr = (xa - xb) / dl  // points outward
    const base = V.length
    for (let i = 0; i <= N; i++) for (const [x, r] of [[xa, ra], [xb, rb]]) {
      const a = i / N * 2 * Math.PI, c = Math.cos(a), d = Math.sin(a), f = r / 1.45 * 0.49
      V.push([x, r * c, r * d, nx, nr * c, nr * d, 0.5 + f * c, 0.5 + f * d, 0].map(v => +v.toFixed(5)))
    }
    for (let i = 0; i < N; i++) { const k = base + i * 2; T.push([k, k + 1, k + 2], [k + 1, k + 3, k + 2]) }
  }
  // the triangles turn the way the pillar's do
  const p = JSON.parse(fs.readFileSync(path.join(beryl, 'pillar.json'))), want = Math.sign(p.triangles.slice(0, 300).reduce((s, t) => s + Math.sign(turn(p.vertices, t)), 0))
  const tris = T.filter(t => Math.abs(turn(V, t)) > 1e-6).map(t => Math.sign(turn(V, t)) === want ? t : [t[0], t[2], t[1]])
  fs.writeFileSync(path.join(art, 'shield.json'), JSON.stringify({ vertices: V, triangles: tris }))
  return [V.length, tris.length, want]
}
fs.mkdirSync(art, { recursive: true })
// his real art (art/fit.py, art/tomod.js), when it is here
const REAL = fs.existsSync(path.join(art, 'branson_outfit.mesh'))
console.log('shield: vertices, triangles, turn', shield().join(' '))
for (const [name, c] of Object.entries(KINDS)) png(`shield_${name}_d.png`, 256, (x, y) => {
  const r = Math.hypot(x - .5, y - .5) / .49, a = Math.atan2(y - .5, x - .5), band = r < .3 || (r > .72 && r < .82), spoke = r > .3 && r < .72 && Math.abs(Math.sin(a * 3)) < .2
  const m = band || spoke || r > .93 ? 1 : 0, steel = .55 + .12 * Math.cos(r * 9)
  return [...c.map(v => m ? v : steel * (0.6 + 0.4 * v)), m ? 1 : 0]
})
png('shield_n.png', 32, () => [.5, .5, 1, 1])
png('shield_s.png', 32, () => [.45, .45, .5, .5])
const LINK = REAL && fs.existsSync(path.join(art, 'branson_link.json')) ? JSON.parse(fs.readFileSync(path.join(art, 'branson_link.json'))) : undefined   // his chain (art/chain.py)
const PICTURES = ['ring_edge', 'spark', 'smoke']
for (const f of PICTURES) fs.copyFileSync(path.join(beryl, f + '.png'), path.join(art, f + '.png'))

// ---- effects ----
const FROM = 'desecrator_default_ult_zombie_AOE_effect', W = 1 / 0.46   // a ring picture's line lies at 0.46 of its width
const mix = (c, k) => c.map(v => +(v + (1 - v) * k).toFixed(3))
const ring = (r, c, life, alpha, from = .4) => ({ picture: 'ring_edge', ground: true, burst: true, life: [life, life], size: [from, .75, .95, 1].map(k => +(k * r * W).toFixed(2)), alpha, color: [mix(c, .3)] })
const sparks = (n, c, speed, size = .4) => ({ picture: 'spark', light: true, burst: true, life: [.25, .7], rate: [n], at: [0, 0, 1.3], dirMin: [-1, -1, -.1], dirMax: [1, 1, .9], speed, force: [0, 0, -14], drag: 1, size: [size, +(size * .7).toFixed(2), 0], sizeVary: .4, alpha: [1, 1, 0], color: [mix(c, .35), c], stretch: 1.5 })
const dust = (n, ringR, speed) => ({ picture: 'smoke', burst: true, tiles: [2, 2], anyFrame: true, life: [.6, 1.2], rate: [n], ring: ringR, ringWidth: .3, at: [0, 0, .4], dirMin: [-1, -1, .05], dirMax: [1, 1, .3], speed, drag: 2.5, size: [.9, 2.2, 3], sizeVary: .3, alpha: [.5, .3, 0], color: [[.86, .8, .74]], turnVary: 1, turn: [0, .12] })
// the taunt while he holds W: see-through waves that shrink from its edge to him, one after the other [M: as he remembers Galio's]. TAUNT = W.radius
const TAUNT = 8, wave = (c, late) => { const at = Array.from({ length: 13 }, (_, i) => (i / 12 + late) % 1)
  return { picture: 'taunt_wave', ground: true, life: [1, 1], size: at.map(k => +((TAUNT - (TAUNT - 1) * k) * W).toFixed(2)), alpha: at.map(k => +(.75 * Math.min(1, k * 5, (1 - k) * 2.5)).toFixed(2)), color: [mix(c, .15)] } }
const drawn = (...layers) => ({ from: FROM, layers })
const BOTH = [.85, .4, .55]
const rim = c => ({ picture: 'spark', light: true, life: [.2, .45], rate: [110], ring: SPIN, ringWidth: .06, at: [0, 0, 1.4], speed: [1, 3], size: [.5, .4, 0], sizeVary: .4, alpha: [.8, .6, 0], color: [c] })
const CHAINS = 47, STEP = 1.3, chainLength = i => i <= 30 ? i * STEP : 30 * STEP + (i - 30) * 6   // the chain's lengths (modifier_Branson_Passive.lua, M.chains, M.chainStep); one picture of it is 1.1 times as long as it is wide
const THICK = 1.5   // the long chain, was 3 [M: half as thick]; the links in the spins: K in art/tomod.js
const BURST = 8   // R's blast [M: close to him] (R.blastRadius)
const SPIN = 17   // R's reach [M] (ability_Branson_R_Spin.lua, tomod.js)
const GROW = 1.5, TWIRL = 6   // Q.grow, Q.spinRadius (ability_Branson_Q_Slam.lua)
const LINE = { blue: [.2, .55, 1], alpha: .5 }   // how far Q reaches: the blue of the ring around Beryl's pillars [M]. Hers has alpha .32, but it has a drawing in it that helps to see it
const PACK = { r: 'earring_1_R_1', l: 'earring_1_L_1' }   // two spare bones (his skeleton has earrings, he has none), set at the ends of the drum on his back (riders)
const effects = {
  // it comes out of the right or the left end of the drum on his back (riders PACK) [M]
  ...Object.fromEntries(Object.keys(PACK).flatMap(side => Array.from({ length: CHAINS }, (_, i) => [`branson_chain_${side}_${i + 1}`, { swap: true, bone: PACK[side], width: THICK, repeat: +(chainLength(i + 1) / (1.1 * THICK)).toFixed(3), from: 'raider_default_R_chainLink_return_effect',   // Kahgen's rope pulled tight (the one on the way out waves), drawn as his chain
    ...(LINK ? { textures: { 'heroes/Raider/shared/textures/vfx_rope.dds': 'chain_strip' } } : {}) }]))),
  branson_plant: { ...drawn(ring(5, [.95, .75, .5], .4, [1, .8, .35, 0]), dust(26, 2.2, [4, 9]), sparks(30, [.95, .75, .5], [6, 13])), sound: 'Play_Sculptor_E_hit' },
  // the ground the big shield breaks (art/broken.py), a picture 10 m wide, for 16 directions: there while it stands, and fading once it leaves
  ...Object.fromEntries(Array.from({ length: 16 }, (_, i) => i).flatMap(i => [
    ['branson_broken_' + (i + 1), drawn({ picture: 'broken_ground', ground: true, life: [60, 60], size: [10], turn: [+(i / 32).toFixed(5)], alpha: [1], sort: 1 })],
    ['branson_mend_' + (i + 1), drawn({ picture: 'broken_ground', ground: true, burst: true, life: [3, 3], size: [10], turn: [+(i / 32).toFixed(5)], alpha: [1, 1, .6, 0], sort: 1 })]])),
  branson_smash: { ...drawn(dust(24, 2.5, [4, 8]), sparks(34, [.95, .7, .45], [6, 13])), sound: 'Play_Sculptor_E_hit' },
  branson_smash_edge: drawn(ring(1.3, [.95, .75, .5], .5, [1, .9, .5, 0]), dust(3, .5, [1, 3]), sparks(5, [.95, .7, .45], [3, 7])),   // one of the spots on the rim of E's half circle (M.Smash)
  branson_hooked: drawn(sparks(8, [.85, .85, .9], [2, 5], .3)),
  // borrowed from shapers who do the same thing [M]: Kahgen's hook, Petrus's spin
  branson_pull_hit: { from: 'raider_default_R_pull_hit_effect', sound: 'Play_Raider_Ult_hit' },
  branson_spin_heal: drawn({ picture: 'spark', light: true, burst: true, life: [.5, .9], rate: [14], ring: 1.4, ringWidth: .3, at: [0, 0, .5], speed: [4, 7], size: [.9, .7, 0], alpha: [0, 1, 0], color: [[.45, 1, .5]], dirMin: [-.1, -.1, 1], dirMax: [.1, .1, 1] }),
  // only on his own screen: where E lands
  branson_landing: drawn({ picture: 'aim_ring', ground: true, life: [2, 2], size: [+(2.5 * W).toFixed(2)], turn: [0, 1], alpha: [1], color: [[1, 1, 1]] }),
  // Q held, only on his own screen [M]: a thin line as far as he can throw, growing for GROW seconds, then full; and the game's circle where it would land (it goes with the cursor, modifier_Branson_Screen.lua)
  branson_aim: drawn({ picture: 'aim_ring', ground: true, life: [2, 2], size: [+(5 * W).toFixed(2)], turn: [0, 1], alpha: [1], color: [[1, 1, 1]] }),
  branson_reach_grow: drawn(...[['line_near', [1, 1, .5, 0, 0, 0, 0]], ['line_far', [0, 0, .5, 1, 1, 1, 1]]].map(([p, a]) => [p, a.map(v => +(v * LINE.alpha).toFixed(2))]).map(([picture, alpha]) => ({ picture, ground: true, burst: true, rate: [1], life: [GROW * 1.5, GROW * 1.5], size: [0, 1, 2, 3, 4, 4, 4].map(k => +(26.5 * k / 4 * W).toFixed(2)), alpha, color: [LINE.blue] }))),
  branson_reach: drawn({ picture: 'line_far', ground: true, life: [2, 2], size: [+(26.5 * W).toFixed(2)], alpha: [LINE.alpha], color: [LINE.blue] }),
  branson_spin_arms: { from: 'artificer_default_spin_armGlow', scale: 2.6 },
  branson_spin_hit: { from: 'artificer_default_spin_impact', sound: 'Play_Artificer_E_hit' },
  branson_blast: { ...drawn(ring(BURST, ORANGE, .5, [1, .9, .4, 0], .1), ring(BURST, PURPLE, .7, [1, .9, .4, 0], .05), dust(40, 3, [6, 14]), sparks(60, ORANGE, [8, 20], .7), sparks(60, PURPLE, [8, 20], .7)), sound: 'Play_KOM_E_big_pod_land' },
  branson_spin: drawn({ picture: 'ring_edge', ground: true, life: [2, 2], size: [+(SPIN * W).toFixed(2)], turn: [0, 1], alpha: [.22], color: [BOTH] }, rim(ORANGE), rim(PURPLE)),
}
for (const [name, c] of Object.entries(KINDS)) {
  const hue = name === 'sentinel' ? 28 : 272
  effects['branson_hit_' + name] = drawn(sparks(18, c, [4, 9], .5))
  // the shield circling while Q is held
  effects['branson_twirl_' + name] = drawn({ picture: 'ring_edge', ground: true, life: [2, 2], size: [+(TWIRL * W).toFixed(2)], turn: [0, 1], alpha: [.3], color: [c] }, { ...rim(c), ring: TWIRL, rate: [70], at: [0, 0, 3] })
  effects['branson_swap_' + name] = drawn(sparks(14, c, [2, 5]), ring(1.8, c, .3, [.9, .6, 0]))
  effects['branson_bulwark_' + name] = drawn({ picture: 'ring_edge', ground: true, life: [6, 6], size: [+(TAUNT * W).toFixed(2)], turn: [0, 1], alpha: [.45], color: [c] }, wave(c, 0), wave(c, .5),
    { picture: 'spark', light: true, life: [.5, .9], rate: [26], ring: 1.8, ringWidth: .1, at: [0, 0, .3], speed: [2, 4], size: [.2, .5, 0], alpha: [0, .8, 0], color: [c], dirMin: [-.1, -.1, 1], dirMax: [.1, .1, 1] })
}

// ---- the entry ----
const y = s => `<font color="#FFFF99">${s}</font>`, g = s => `<font color="#55FF55">${s}</font>`, dmg = `${y('~rankUpText0x0f7cd85d.damage~')} (${g('+~addDamage~')})`
const S = '<font color="#FF9933">Sentinel</font>', M = '<font color="#BB66FF">Sanctum</font>', ico = 'Heroes/Sculptor/shared/ui/textures/sculptor_'
// what the next rank brings, under the text, as every shipped ability has it: ~rankUpText<label>.<token>~ (rankUpTextPercent: with a %) in place of ~token~.
// Labels: 0x0f7cd85d Damage, 0x0f7e9201 Healing, 0x0f7e8b41 Percent Damage Reduction, 0x4d5b0100 ours
const about = 'Branson held the gate alone for a night with two shields: Sentinel, forged to stop steel, and Sanctum, blessed to stop sorcery. Chained to both, he has learned that a wall can also be thrown. Whatever strikes him makes him stronger, and he gives all of it back.'
const lines = [
  'Chain Slam', `Deals up to ${dmg} damage, shared by the spin and the slam.<br><br><b>Hold: spin.</b> The shield Branson isn't holding circles him and hits twice a second, spending up to ${y('~spinShare~%')} of the damage. The longer he holds, the farther he can throw.<br><br><b>Release: slam.</b> Throws it to the cursor and deals all the damage that is left, at least ${y('~slamShare~%')}. It gets stuck for a moment.<br><br><b>Press again: pull.</b> It rips back and hooks enemy Shapers in its path. It also returns after ~planted~ seconds or if he walks too far. The cooldown starts once he has it back.<br><br>Up to ${y('~charge~%')} more damage with charge. The damage is magical while he holds ${S}, physical while he holds ${M}.`,
  'Hold to spin your spare shield, release to slam it at the cursor, press again to pull it back and hook enemies.',
  'Chain Shield', `Branson pulls himself to his planted shield and smashes the ground where he lands. With no shield planted, he smashes the ground where he stands. Hits a half circle towards the cursor. Deals ${dmg} damage, up to ${y('~charge~%')} more with charge, and slows them by ${y('~rankUpTextPercent0x4d5b0101.slow~%')} for ~precision1.slowLong~ seconds, up to ${y('~precision1.slowFull~%')} with charge. The shield stays planted.<br><br>The damage is magical while he holds ${S}, physical while he holds ${M}.`,
  'Smash the ground around you. If a shield is planted, pull yourself to it first.',
  'Sentinel & Sanctum', `<b>Tap:</b> swap shields. ${S} blocks physical damage, ${M} magical damage. No cooldown. While a shield is planted, the swap waits until it is back.<br><br><b>Hold: Bulwark.</b> Nearby enemies are taunted: they stop and can only attack him, for as long as he holds, up to ~precision1.rankUpText0x4d5b0100.taunt~ seconds, and up to ~precision1.longer~ seconds more with charge. Meanwhile Branson takes ${y('~rankUpTextPercent0x0f7e8b41.block~%')} less damage of the held shield's type, up to ~more~% more with charge. That damage builds ${y('~charges~')} times the charge. He can't attack or use his other abilities.<br><br>After a hold, both the hold and the swap are on cooldown.`,
  'Tap to swap shields. Hold to taunt nearby enemies and block; then the ability goes on cooldown.',
  'Ironclad Retribution', `Needs ~needs~ charge.<br><br><b>Hold: spin.</b> Every charge he spends heals him for ${y('~precision2.heals~%')} of his maximum Health (all ${y('100')}: ${g('~healsAll~')}). He gains no charge meanwhile. Every half second he deals ${y('~rankUpText0x0f7cd85d.spin~')} (${g('+~addSpin~')}) damage around him, and enemies hit lose Armor and Magic Resistance, up to ~shred~%. He moves ~slow~% slower and can't be stunned.<br><br><b>Release: blast.</b> Both shields fly straight back and hook enemy Shapers in their way. Then the charge he has left blasts enemies close to him for ${y('~precision1.rankUpText0x0f7cd85d.blast~')} damage per charge (all ${y('100')}: ${y('~blastAll~')}) (${g('+~addBlast~')}). No charge left, no blast.<br><br>Spin longer to heal more. Release sooner to hit harder. Half of all damage is physical, half magical.`,
  'Hold to spin: burning charge heals you. Release to blast enemies with the charge you have left.',
  "Vanguard's Resolve", `All of Branson's bonus Armor and Magic Resistance go to the shield he holds: Armor with ${S}, Magic Resistance with ${M}. Being hit by the damage type it blocks builds charge, up to 100. Charge never fades; dying costs him half.<br><br>Charge gives up to ${y('~haste~')} Haste, more as he levels, makes Chain Slam and Chain Shield stronger, and his basic attacks deal up to ${y('~basic~%')} more damage. It also gives Health Regen, more the more Health he is missing: up to ${y('~regen~%')} of his maximum Health every 5 seconds.`,
  'All bonus Armor and Magic Resistance go to the held shield. Blocking its damage type builds charge.',
  'Taunted', 'Forced to attack Branson.',
  'Hooked', 'Pulled in by one of Branson\'s shields.',
  'Pull Back', `Branson pulls the planted shield back: enemies next to it on his side and in its path are hooked to him.`, 'Pull the shield back and hook enemies to you.',
  'Slowed', 'Slowed by Branson\'s Chain Shield.',
]
const texts = { '0x1114957a': 'Branson', '0x612acf79': 'Branson', '0x0e5354e1': `<font size="20"><b>Branson, Dual Shield Master</b><br></font><font size="14">${about}</font>` }
texts['0x4d5b0100'] = '~3~Taunt Duration'
texts['0x4d5b0101'] = '~3~Slow'
lines.forEach((t, i) => { texts['0x4d5b' + (i + 1).toString(16).padStart(4, '0')] = t })
const SHINE = { DiffuseTint: [1, 1, 1], SpecularTint: [1, 1, 1], ReflectTint: [.12, .14, .18], EmissiveLevel: [1], GlowLevel: [.4] }
const look = (p, dim = '') => ({ diffuse: `branson_${p}${dim}_d.png`, normal: `branson_${p}_n.png`, specular: `branson_${p}_s.png` })
const model = kind => ({ from: 'snowQueen_crystala', mesh: REAL ? `branson_shield_${kind}.json` : 'shield.json', animations: 'shield_moves.json',
  ...(REAL ? look('shield_' + kind) : { diffuse: `shield_${kind}_d.png`, normal: 'shield_n.png', specular: 'shield_s.png' }), material: SHINE })
// his body. A shield on his arm shows unless it is thrown; its aura shows while he holds it, and both show in R (modifier_Branson_Passive.lua, worn)
const GLOW = { EmissiveLevel: [.8], GlowLevel: [.3] }
const body = [{ mesh: 'branson_outfit.mesh', ...look('outfit'), material: GLOW }, { mesh: 'branson_head.mesh', ...look('head'), material: { EmissiveLevel: [0], GlowLevel: [0] } },
  ...Object.keys(KINDS).map(k => ({ mesh: `branson_arm_${k}.mesh`, ...look('shield_' + k), material: GLOW, name: `branson_${k}_arm` })),
  ...Object.keys(KINDS).map(k => ({ mesh: `branson_aura_${k}.mesh`, diffuse: `branson_aura_${k}_d.png`, glow: true, name: `branson_${k}_aura` })),
  ...Object.keys(KINDS).map(k => ({ mesh: `branson_chain_${k}.mesh`, ...look('orbit_' + k), material: GLOW, name: `branson_${k}_chain` }))]
fs.writeFileSync(path.join(art, 'shield_moves.json'), JSON.stringify({ idle: { length: 1, loop: true }, death: { length: 1, loop: false } }))
// bones nothing else hangs on (Renzo's fingers; his hands are fists): the big shields ride along with his forearms, out of sight in every move
// that also plays where no script runs (shaper select, cards, end of a match), so the normal ones show there. The chains of R only show in R
const NO_SCRIPT = ['sculptor_idle_only', 'sculptor_idle', 'sculptor_idle_lobby', 'idle_lobby_test', 'selected', 'hover_collectioncard', 'bake_collectioncard', 'collectioncard', 'victory_idle1', 'victory_idle2', 'defeat_idle1', 'defeat_idle2']
// his auras (art/tomod.js, MARKS): Sanctum's rings turn, streaks fly off Sentinel's corners, stars drift around Sanctum's rim [M]
const MARKS = JSON.parse(fs.readFileSync(path.join(mod, 'art/branson_aura_marks.json')))
const axle = m => ({ at: m.at.map(x => +x.toFixed(3)), axis: m.axis.map(x => +x.toFixed(4)), every: 6, same: 4 })
const unit = v => v.map(x => x / Math.hypot(...v)), away = (v, wide) => [v.map(x => +(x - wide).toFixed(3)), v.map(x => +(x + wide).toFixed(3))]
const MOTE = {
  sentinel: (at, out) => { const [dirMin, dirMax] = away(unit(out), .25); return { picture: 'mote_sentinel', light: true, life: [.35, .7], rate: [6], at, dirMin, dirMax, speed: [2, 4.5], drag: 1.5, size: [1.5, 1.1, 0], sizeVary: .4, alpha: [0, 1, .7, 0], color: [[1, .75, .4], ORANGE], stretch: 1.5 } },
  sanctum: (at, out) => { const [dirMin, dirMax] = away(unit(out), .8); return { picture: 'mote_sanctum', light: true, life: [1, 2], rate: [2], at, dirMin, dirMax, speed: [.2, .7], size: [.4, 1.7, 1.3, 0], sizeVary: .5, alpha: [0, 1, .8, 0], color: [[.9, .75, 1], PURPLE], turnVary: .1 } } }
// on his arm they say that a shot is loaded (W's tap), so they must be seen at a glance
const loaded = m => ({ ...m, rate: m.rate.map(v => v * 3), size: m.size.map(v => +(v * 1.6).toFixed(2)) })
for (const k in MARKS) for (const part in MARKS[k]) { const m = MARKS[k][part]; effects[`branson_motes_${part}_${k}`] = { ...drawn(...m.rim.map((at, i) => part === 'arm' ? loaded(MOTE[k](at, m.out[i])) : MOTE[k](at, m.out[i]))), from: "warlock_knight_passive_glow_sparks_effect_sentinel", bone: m.bone } }
const riders = { earring_1_R_1: { on: 'spine_3_C_1', at: [1.55, -1.3, 6.6] }, earring_1_L_1: { on: 'spine_3_C_1', at: [-1.55, -1.3, 6.6] },   // PACK: where the chains come out; the drum's ends as measured in his mesh
  finger_1_R_1: { on: 'arm_2_R_1', fold: [...NO_SCRIPT, 'spin_round'] }, finger_1_L_1: { on: 'arm_2_L_1', fold: [...NO_SCRIPT, 'spin_round'] },
  lid_1_R_1: { on: 'arm_2_R_1', fold: ['twirl_sanctum'] }, lid_1_L_1: { on: 'arm_2_L_1', fold: ['twirl_sentinel'] },   // the shields on his arms
  eye_1_R_1: { on: 'arm_3_R_1', level: true, only: ['twirl_sanctum'] }, eye_1_L_1: { on: 'arm_3_L_1', level: true, only: ['twirl_sentinel'] },   // off his arm, on a short chain (tomod.js LEASH)
  finger_1_R_2: { on: 'arm_3_R_1', level: true, only: ['spin_round'] }, finger_1_L_2: { on: 'arm_3_L_1', level: true, only: ['spin_round'] },
  finger_1_L_3: { on: 'arm_2_L_1', fold: [...NO_SCRIPT, 'spin_round'], turn: axle(MARKS.sanctum.arm) }, finger_1_R_3: { on: 'arm_3_L_1', level: true, only: ['spin_round'], turn: axle(MARKS.sanctum.far) } }
// the arm with the held shield hangs lower than Raina's, so his face shows over it [M]: which way upper arm and forearm point (x = to that arm's side, y = forward, z = up)
const LOW = Object.fromEntries(['stand', 'run', 'stop'].map(n => [n, [[.45, .62, -.8], [-.75, .5, -.35]]]))
// his run: hips and chest face this much of the way forward, not sideways as Raina's; legs, arms, head stay [M]
const HIPS = [11, 5.5, .2]   // Raina's hips hardly move in this run (3 degrees; 24 in her other one) [M: "feels really awkward"]: turn and tilt to each side in degrees, and the shift over the standing leg
const FORWARD = .7
const low = (k, [upper, fore]) => { const right = k === 'sentinel', at = v => [right ? v[0] : -v[0], v[1], v[2]], s = right ? 'R' : 'L'; return { [`arm_1_${s}_1`]: at(upper), [`arm_2_${s}_1`]: at(fore) } }
// the other arm hangs relaxed in front of him: elbow bent, hand near the belly button, the shield up over chest and shoulder [M] (reference/ready-stance.png)
const REST = [[.45, .05, -.9], [.4, .85, .12]], ROLL = -88, RUN = [[.45, .3, -.85], [-.75, .75, .1]]   // standing, his chest faces sideways; running, forward
const rolled = (k, r) => ({ [k === 'sentinel' ? 'arm_2_R_1' : 'arm_2_L_1']: k === 'sentinel' ? -r : r })   // the forearm turned, so the shield's face looks away from his chest
const other = k => k === 'sentinel' ? 'sanctum' : 'sentinel'
// Q held [M: "we just spin HIM, like petrus, and the shield swings outward from him"]: he turns around himself as in the ult, one arm straight out with the shield he
// isn't holding at the end of its short chain, a little behind the arm, as it is heavy; the other arm keeps its shield before him. TURN = Q.every: one turn, one hit
const TURN = .5, twirl = k => { const right = k === 'sanctum', s = right ? 'R' : 'L', out = (back, up) => [right ? 1 : -1, right ? -back : back, up]
  return { still: true, length: TURN, round: 1, point: { ...low(k, LOW.stand), [`arm_1_${s}_1`]: out(.1, -.05), [`arm_2_${s}_1`]: out(.2, 0), [`arm_3_${s}_1`]: out(.35, 0) } } }
// Q pressed again [M: "his arm can 'catch' the shield on his arm as it flies back"]: the free arm stretched to where the shield comes from (the chain from the drum lies along it), then
// it takes the shield and folds back. Over his legs' own move. REACHES: degrees from straight ahead to the free arm's side, and how far the chest turns along. The same order in M.reaches
const REACHES = [[0, -35, 116], [55, -10, 152], [105, 10, 197], [155, 30, 227], [-50, -50, 110]], free = k => k === 'sanctum' ? 'R' : 'L', way = k => k === 'sanctum' ? 1 : -1
const arm = (k, upper, fore) => Object.fromEntries([['arm_1_', upper], ['arm_2_', fore], ['arm_3_', fore]].map(([b, d]) => [b + free(k) + '_1', [d[0] * way(k), d[1], d[2]]]))
const ready = k => ({ from: 'guardian', anim: 'guardian_w_forward_run', mirror: k === 'sentinel', still: true, even: true, forward: FORWARD })
const spun = (k, r) => ({ ['arm_2_' + free(k) + '_1']: r * way(k) })   // the forearm turned around itself: the twist these poses would have otherwise (measured: art/twist.js)
const reach = (k, [deg, turn, r]) => { const a = deg * Math.PI / 180, to = z => [+Math.sin(a).toFixed(3), +Math.cos(a).toFixed(3), z]
  return { ...ready(k), length: .6, blendIn: .07, point: { ...low(k, LOW.run), ...arm(k, to(-.12), to(-.05)) }, roll: spun(k, r), keys: [{ at: 0, turn: -turn * way(k) }] } }
// 360 = as it is: from 60 the short way, or the forearm turns all the way round with the shield
const tuck = k => ({ ...ready(k), length: .34, blendIn: .08, point: { ...low(k, LOW.run), ...arm(k, RUN[0], RUN[1]) }, keys: [{ at: 0, turn: -8 * way(k), point: arm(k, [.75, -.1, -.6], [.25, .95, .1]), roll: spun(k, 60) }, { at: .3, turn: 0, point: arm(k, RUN[0], RUN[1]), roll: spun(k, 360) }] })
// R: both arms straight out, turning around himself. ROUND = M.round in modifier_Branson_Passive.lua
const ROUND = .9, OUT = { arm_1_R_1: [1, 0, .06], arm_2_R_1: [1, 0, .02], arm_3_R_1: [1, 0, 0], arm_1_L_1: [-1, 0, .06], arm_2_L_1: [-1, 0, .02], arm_3_L_1: [-1, 0, 0] }
const out = { format: 1, id: 'branson', title: 'Branson', description: 'Adds Branson, a new shaper. Changes nothing else.', newShaper: {
  key: 'branson', name: 'Branson', about, from: 'sculptor', white: true, ...(REAL ? { body } : {}),
  stats: { resourceChunks: 1, baseHealth: 515, healthPerLevel: 77, baseHealthRegen: 7.5, healthRegenPerLevel: .65, basePhysicalDamageReduction: 19, physicalDamageReductionPerLevel: 2.6, baseMagicalDamageReduction: 33, magicalDamageReductionPerLevel: .5, basicAttackDamagePerLevel: 2.4, attackSpeedPercentPerLevel: .031, baseMovementSpeed: 11.48 },   // Basko's [M], but Armor and Magic Resistance grow slower (3.4 and 1): his shield is his armor [M 2026-12-30],
  // the shop's recommended row, by what an item is for, not an order to buy in [M: his new-player build]
  recommendedItems: { start: ['Basic_Life', 'Consumable_Potion_HealingPotion'], core: ['Legendary_Hope', 'Legendary_Inevitability', 'Legendary_Ambition'], offensive: ['Legendary_Impulse', 'Legendary_Vengeance'], defensive: ['Legendary_Subjugation', 'Legendary_Rebirth'] },
  abilities: { passiveAbility: 'modifier_Branson_Passive', basicAbility: 'ability_Branson_Basic', specialAbility1: 'ability_Branson_Q_Slam', specialAbility2: 'ability_Branson_W_Shields', specialAbility3: 'ability_Branson_E_Pull', specialAbility4: 'ability_Branson_R_Spin', alternateAbility1: 'ability_Branson_Q_Back' },
  icons: Object.fromEntries(['q', 'q_back', 'w_sentinel', 'w_sanctum', 'e', 'e_dark', 'r', 'r_dark', 'p', 'taunt'].map(k => ['branson_' + k, `icon_${k}.png`])),   // drawn by ../shaper-icons
  faces: { portrait: 'icon_portrait.png', card: 'icon_card.png', minimap: 'icon_minimap.png' },
  pictures: { aim_ring: 'aim_ring.png', line_far: 'line_far.png', line_near: 'line_near.png', broken_ground: 'broken_ground.png', ...Object.fromEntries(PICTURES.map(k => [k, k + '.png'])), ...(LINK ? { chain_strip: 'branson_chain_strip.png', chain_wave: 'branson_chain_wave.png' } : {}), taunt_wave: 'taunt_wave.png', mote_sentinel: 'branson_mote_sentinel_d.png', mote_sanctum: 'branson_mote_sanctum_d.png' },
  quietMoves: ['sculptor_q_attack', 'sculptor_e_attack'],
  // Raina's stance behind her shield, her run in it and her overhead slam [M]. As she does it = Sanctum held (left arm forward, the right one slams); mirrored = Sentinel held.
  moves: Object.fromEntries(['sanctum', 'sentinel'].flatMap(k => [['stand', 'w_idle1', true], ['run', 'w_forward_run', true], ['stop', 'w_walkstop', false, .1], ['slam', 'basic_attack1', false, .1], ['twirl', 'idle1', true, .12]]
    .map(([n, anim, loop, blendIn = 0, from = 'guardian']) => [n + '_' + k, { from, anim: from + '_' + anim, mirror: k === 'sentinel', loop, blendIn, even: true, ...(LOW[n] ? { point: { ...low(k, LOW[n]), ...low(other(k), n === 'run' ? RUN : REST) }, ...(n === 'run' ? {} : { roll: rolled(other(k), ROLL) }) } : {}), ...(n === 'run' ? { forward: FORWARD, hips: HIPS } : {}), ...(n === 'twirl' ? twirl(k) : {}) }]).concat(['sentinel', 'sanctum'].flatMap(k => [...REACHES.map((r, i) => [`reach${i + 1}_${k}`, reach(k, r)]), ['tuck_' + k, tuck(k)]])).concat([['spin_round', { even: true, from: 'guardian', anim: 'guardian_idle1', still: true, length: ROUND, round: 1, loop: true, blendIn: .15, point: OUT }]]))),
  riders,
  models: { branson_sentinel: model('sentinel'), branson_sanctum: model('sanctum') }, effects, texts } }
fs.writeFileSync(path.join(mod, 'mod.json'), JSON.stringify(out, null, 2) + '\n')
console.log('about', about.length, 'characters,', Object.keys(effects).length, 'effects')

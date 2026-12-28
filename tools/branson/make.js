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
const REACH = 5.6   // the middle of the spinning shields; the spin hits to 6.5
const turn = (v, t) => { const [a, b, c] = t.map(k => v[k]), u = [0, 1, 2].map(i => b[i] - a[i]), w = [0, 1, 2].map(i => c[i] - a[i]); return (u[1] * w[2] - u[2] * w[1]) * a[3] + (u[2] * w[0] - u[0] * w[2]) * a[4] + (u[0] * w[1] - u[1] * w[0]) * a[5] }
// the spin: the same shield out at the end of a chain, seen from him. Its animation turns it around him
function spin(V, tris, want, file, steel = [.71, .62], link) {
  const O = V.map(v => [+(v[0] + REACH).toFixed(5), v[1], +(v[2] + 1.5).toFixed(5), ...v.slice(3)]), OT = tris.slice()
  const box = (x, half) => {   // one chain link: a small box in the dark steel of the picture
    for (const [n, u, w] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const side of [-1, 1]) {
      const base = O.length, normal = [0, 0, 0]; normal[n] = side
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = [x, 0, 1.5]; q[n] += side * half[n]; q[u] += a * half[u]; q[w] += b * half[w]; O.push([...q.map(k => +k.toFixed(5)), ...normal, ...steel, 0]) }
      for (const t of [[base, base + 1, base + 2], [base, base + 2, base + 3]]) OT.push(Math.sign(turn(O, t)) === want ? t : [t[0], t[2], t[1]])
    }
  }
  if (link) {   // his own links, every other one turned a quarter; one picture holds the shield (left half) and the chain (right half)
    for (const v of O) v[6] = +(v[6] / 2).toFixed(5)
    const K = 10, step = .0609 * K
    for (let x = 0.8, i = 0; x < REACH - 0.4; x += step, i++) {
      const at = O.length, q = ([a, b, c]) => i % 2 ? [a, -c, b] : [a, b, c]
      for (const v of link.V) { const p = q(v.slice(0, 3).map(k => k * K)); O.push([+(p[0] + x).toFixed(5), +p[1].toFixed(5), +(p[2] + 1.5).toFixed(5), ...q(v.slice(3, 6)).map(k => +k.toFixed(5)), +(.5 + v[6] / 2).toFixed(5), v[7], 0]) }
      for (const t of link.T) { const n = t.map(k => k + at); OT.push(Math.sign(turn(O, n)) === want ? n : [n[0], n[2], n[1]]) }
    }
  } else for (let x = 0.8, i = 0; x < REACH - 0.5; x += 0.36, i++) box(x, i % 2 ? [.2, .13, .05] : [.2, .05, .13])
  fs.writeFileSync(path.join(art, file), JSON.stringify({ vertices: O, triangles: OT }))
}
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
  spin(V, tris, want, 'orbit.json')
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
if (REAL) for (const k of Object.keys(KINDS)) { const j = JSON.parse(fs.readFileSync(path.join(art, `branson_shield_${k}.json`))); spin(j.vertices, j.triangles, 1, `branson_orbit_${k}.json`, j.steel, LINK) }
const PICTURES = ['ring_edge', 'spark', 'smoke']
for (const f of PICTURES) fs.copyFileSync(path.join(beryl, f + '.png'), path.join(art, f + '.png'))

// ---- effects ----
const FROM = 'desecrator_default_ult_zombie_AOE_effect', W = 1 / 0.46   // a ring picture's line lies at 0.46 of its width
const mix = (c, k) => c.map(v => +(v + (1 - v) * k).toFixed(3))
const ring = (r, c, life, alpha, from = .4) => ({ picture: 'ring_edge', ground: true, burst: true, life: [life, life], size: [from, .75, .95, 1].map(k => +(k * r * W).toFixed(2)), alpha, color: [mix(c, .3)] })
const sparks = (n, c, speed, size = .4) => ({ picture: 'spark', light: true, burst: true, life: [.25, .7], rate: [n], at: [0, 0, 1.3], dirMin: [-1, -1, -.1], dirMax: [1, 1, .9], speed, force: [0, 0, -14], drag: 1, size: [size, +(size * .7).toFixed(2), 0], sizeVary: .4, alpha: [1, 1, 0], color: [mix(c, .35), c], stretch: 1.5 })
const dust = (n, ringR, speed) => ({ picture: 'smoke', burst: true, tiles: [2, 2], anyFrame: true, life: [.6, 1.2], rate: [n], ring: ringR, ringWidth: .3, at: [0, 0, .4], dirMin: [-1, -1, .05], dirMax: [1, 1, .3], speed, drag: 2.5, size: [.9, 2.2, 3], sizeVary: .3, alpha: [.5, .3, 0], color: [[.86, .8, .74]], turnVary: 1, turn: [0, .12] })
const drawn = (...layers) => ({ from: FROM, layers })
const BOTH = [.85, .4, .55]
const rim = c => ({ picture: 'spark', light: true, life: [.2, .45], rate: [40], ring: 6.5, ringWidth: .06, at: [0, 0, 1.4], speed: [1, 3], size: [.5, .4, 0], sizeVary: .4, alpha: [.8, .6, 0], color: [c] })
const effects = {
  branson_chain: { width: 3, repeat: 8, from: 'raider_default_R_chainLink_return_effect',   // Kahgen's rope pulled tight (the one on the way out waves), drawn as his chain
    ...(LINK ? { textures: { 'heroes/Raider/shared/textures/vfx_rope.dds': 'chain_strip' } } : {}) },
  branson_plant: { ...drawn(ring(5, [.95, .75, .5], .4, [1, .8, .35, 0]), dust(26, 2.2, [4, 9]), sparks(30, [.95, .75, .5], [6, 13])), sound: 'Play_Sculptor_E_hit' },
  branson_smash: { ...drawn(ring(5.5, [.95, .75, .5], .45, [1, .8, .35, 0]), dust(24, 2.5, [4, 8]), sparks(34, [.95, .7, .45], [6, 13])), sound: 'Play_Sculptor_E_hit' },
  branson_hooked: drawn(sparks(8, [.85, .85, .9], [2, 5], .3)),
  branson_roar: drawn(ring(8, [1, .25, .15], .4, [.9, .7, .3, 0], .15)),
  branson_blast: { ...drawn(ring(7.5, ORANGE, .5, [1, .9, .4, 0], .2), ring(7.5, PURPLE, .7, [1, .9, .4, 0], .1), dust(26, 3, [5, 11]), sparks(40, ORANGE, [8, 17], .5), sparks(40, PURPLE, [8, 17], .5)), sound: 'Play_KOM_E_big_pod_land' },
  branson_spin: drawn({ picture: 'ring_edge', ground: true, life: [2, 2], size: [+(6.5 * W).toFixed(2)], turn: [0, 1], alpha: [.45], color: [BOTH] }, rim(ORANGE), rim(PURPLE)),
}
for (const [name, c] of Object.entries(KINDS)) {
  effects['branson_hit_' + name] = drawn(sparks(18, c, [4, 9], .5))
  effects['branson_swap_' + name] = drawn(sparks(14, c, [2, 5]), ring(1.8, c, .3, [.9, .6, 0]))
  effects['branson_bulwark_' + name] = drawn({ picture: 'ring_edge', ground: true, life: [3, 3], size: [+(1.9 * W).toFixed(2)], turn: [0, 1], alpha: [.8], color: [c] },
    { picture: 'spark', light: true, life: [.5, .9], rate: [26], ring: 1.8, ringWidth: .1, at: [0, 0, .3], speed: [2, 4], size: [.2, .5, 0], alpha: [0, .8, 0], color: [c], dirMin: [-.1, -.1, 1], dirMax: [.1, .1, 1] })
}

// ---- the entry ----
const y = s => `<font color="#FFFF99">${s}</font>`, g = s => `<font color="#55FF55">${s}</font>`, dmg = `${y('~damage~')} (${g('+~addDamage~')})`
const S = '<font color="#FF9933">Sentinel</font>', M = '<font color="#BB66FF">Sanctum</font>', ico = 'Heroes/Sculptor/shared/ui/textures/sculptor_'
const about = 'Branson held the gate alone for a night with two shields: Sentinel, forged to stop steel, and Sanctum, blessed to stop sorcery. Chained to both, he has learned that a wall can also be thrown. Whatever strikes him makes him stronger, and he gives all of it back.'
const lines = [
  'Chain Slam', `Branson slams the shield he isn't holding into the ground, dealing ${dmg} damage around it, up to ${y('~charge~%')} more with charge. The shield stays planted on its chain for ~planted~ seconds.<br><br>Press again, or let the time run out, to pull it back: enemies next to it on Branson's side and in its path are hooked to him.<br><br>The damage is physical while he holds ${S}, magical while he holds ${M}.`,
  'Slam a shield into the ground on its chain, hitting everyone around it. It stays planted; press again to pull it back and hook enemies to you.',
  'Chain Shield', `Only while a shield is planted. Branson pulls himself to it and smashes the ground where he lands, dealing ${dmg} damage to enemies around him, up to ${y('~charge~%')} more with charge. The shield stays planted.<br><br>The damage is physical while he holds ${S}, magical while he holds ${M}.`,
  'Pull yourself to your planted shield and smash the ground where you land.',
  'Sentinel & Sanctum', `<b>Tap:</b> swap shields. Not while one is planted. ${S} blocks physical damage, ${M} magical damage.<br><br><b>Hold: Bulwark.</b> Taunts nearby enemies for ~taunt~.~tauntTenths~ seconds. While holding, up to ~longest~.~longestTenths~ seconds, Branson takes ${y('~block~%')} less damage of the held shield's type and is healed for ${g('~heal~%')} of what he blocks. He is slowed and can't attack or use his other abilities.<br><br>An enemy can't be taunted again until ~immune~ seconds after the taunt ended.`,
  'Tap to swap shields. Hold to taunt nearby enemies and block, healing for part of the damage.',
  'Ironclad Retribution', `Needs ~needs~ charge. <b>Hold:</b> Branson spins with both shields, moving faster, and can't be stunned or knocked up. His charge drains; every ${y('100')} charge deals ${y('~perCharge~')} (${g('+~addDamage~')}) physical and as much magical damage to enemies around him and lowers their Armor and Magic Resistance by up to ~shred~%. His bonus Armor and Magic Resistance are shared evenly.<br><br><b>Release:</b> both shields hook enemies in, then all remaining charge blasts outward, dealing ~blast~% more per charge. If the charge runs dry there is no blast.`,
  'Hold to spin with both shields, burning charge. Release to hook enemies in and blast them with what is left.',
  "Vanguard's Resolve", `All of Branson's bonus Armor and Magic Resistance go to the shield he holds: Armor with ${S}, Magic Resistance with ${M}. Being hit by the damage type it blocks builds charge, up to 100. Charge never fades; dying costs him half.<br><br>Charge gives up to ${y('~haste~')} Haste and makes Chain Slam and Chain Shield stronger.`,
  'All bonus Armor and Magic Resistance go to the held shield. Blocking its damage type builds charge.',
  'Taunted', 'Forced to attack Branson.',
  'Hooked', 'Pulled in by one of Branson\'s shields.',
  'Pull Back', `Branson pulls the planted shield back: enemies next to it on his side and in its path are hooked to him.`, 'Pull the shield back and hook enemies to you.',
]
const texts = { '0x1114957a': 'Branson', '0x612acf79': 'Branson', '0x0e5354e1': `<font size="20"><b>Branson, Dual Shield Master</b><br></font><font size="14">${about}</font>` }
lines.forEach((t, i) => { texts['0x4d5b' + (i + 1).toString(16).padStart(4, '0')] = t })
const SHINE = { DiffuseTint: [1, 1, 1], SpecularTint: [1, 1, 1], ReflectTint: [.12, .14, .18], EmissiveLevel: [1], GlowLevel: [.4] }
const look = (p, dim = '') => ({ diffuse: `branson_${p}${dim}_d.png`, normal: `branson_${p}_n.png`, specular: `branson_${p}_s.png` })
const model = kind => ({ from: 'snowQueen_crystala', mesh: REAL ? `branson_shield_${kind}.json` : 'shield.json', animations: 'shield_moves.json',
  ...(REAL ? look('shield_' + kind) : { diffuse: `shield_${kind}_d.png`, normal: 'shield_n.png', specular: 'shield_s.png' }), material: SHINE })
// his body: the shields on his arms are there twice, lit (the held one) and dark; the scripts show one of the two or none. Lit last: that one shows where no script runs (shaper select)
const GLOW = { EmissiveLevel: [.8], GlowLevel: [.3] }
const body = [{ mesh: 'branson_outfit.mesh', ...look('outfit'), material: GLOW }, { mesh: 'branson_head.mesh', ...look('head'), material: { EmissiveLevel: [0], GlowLevel: [0] } },
  ...Object.keys(KINDS).flatMap(k => ['dim', 'lit'].map(l => ({ mesh: `branson_arm_${k}${l === 'lit' ? '_big' : ''}.mesh`, ...look('shield_' + k, l === 'dim' ? '_dim' : ''), material: GLOW, name: `branson_${k}_${l}` })))]
fs.writeFileSync(path.join(art, 'shield_moves.json'), JSON.stringify({ idle: { length: 1, loop: true }, death: { length: 1, loop: false } }))
const round = [...Array(13)].map((_, i) => [+(i / 12 * .65).toFixed(4), i * 30])   // a round in 0.65 s
fs.writeFileSync(path.join(art, 'orbit_moves.json'), JSON.stringify({ idle: { length: .65, loop: true, turn: round }, death: { length: 1, loop: false } }))
const orbit = kind => ({ ...model(kind), ...(LINK ? look('orbit_' + kind) : {}), mesh: REAL ? `branson_orbit_${kind}.json` : 'orbit.json', animations: 'orbit_moves.json' })
const out = { format: 1, id: 'branson', title: 'Branson', description: 'Adds Branson, a new shaper. Changes nothing else.', newShaper: {
  key: 'branson', name: 'Branson', about, from: 'sculptor', white: true, ...(REAL ? { body } : {}),
  stats: { resourceChunks: 1, baseHealth: 530, healthPerLevel: 78, baseHealthRegen: 8, healthRegenPerLevel: .75, basePhysicalDamageReduction: 20, physicalDamageReductionPerLevel: 3.1, baseMagicalDamageReduction: 33, magicalDamageReductionPerLevel: 1, basicAttackDamagePerLevel: 2.85, attackSpeedPercentPerLevel: .024 },
  abilities: { passiveAbility: 'modifier_Branson_Passive', basicAbility: 'ability_Branson_Basic', specialAbility1: 'ability_Branson_Q_Slam', specialAbility2: 'ability_Branson_W_Shields', specialAbility3: 'ability_Branson_E_Pull', specialAbility4: 'ability_Branson_R_Spin', alternateAbility1: 'ability_Branson_Q_Back' },
  tintedIcons: { branson_w_sentinel: { from: ico + 'w_active_full.dds', hue: 28 }, branson_w_sanctum: { from: ico + 'w_active_full.dds', hue: 280 }, branson_q_out: { from: ico + 'q_active_full.dds', hue: 28 }, branson_q_back: { from: ico + 'q_active_full.dds', hue: 125 } },
  darkIcons: { branson_e_dark: ico + 'e_active_full.dds', branson_r_dark: ico + 'r_active_full.dds' },
  pictures: { ...Object.fromEntries(PICTURES.map(k => [k, k + '.png'])), ...(LINK ? { chain_strip: 'branson_chain_strip.png', chain_wave: 'branson_chain_wave.png' } : {}) },
  quietMoves: ['sculptor_q_attack', 'sculptor_e_attack'],
  // Raina's stance behind her shield, her run in it and her overhead slam [M]. As she does it = Sanctum held (left arm forward, the right one slams); mirrored = Sentinel held. pull = Kahgen's heave on the chain
  moves: Object.fromEntries(['sanctum', 'sentinel'].flatMap(k => [['stand', 'w_idle1', true], ['run', 'w_forward_run', true], ['stop', 'w_walkstop', false, .1], ['slam', 'basic_attack1', false, .1], ['pull', 'r_yank_outtro', false, .05, 'raider']]
    .map(([n, anim, loop, blendIn = 0, from = 'guardian']) => [n + '_' + k, { from, anim: from + '_' + anim, mirror: k === 'sentinel', loop, blendIn }]))),
  models: { branson_sentinel: model('sentinel'), branson_sanctum: model('sanctum'), branson_orbit_sentinel: orbit('sentinel'), branson_orbit_sanctum: orbit('sanctum') }, effects, texts } }
fs.writeFileSync(path.join(mod, 'mod.json'), JSON.stringify(out, null, 2) + '\n')
console.log('about', about.length, 'characters,', Object.keys(effects).length, 'effects')

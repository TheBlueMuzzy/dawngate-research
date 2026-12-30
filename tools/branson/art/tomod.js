// Puts Branson's fitted body and shields into the mod: node tomod.js <folder fit.py wrote>   Then: node ../make.js
// The files are his own art: in .gitignore until Muzzy says they may be public. Without them make.js uses the stand-ins.
const fs = require('fs'), path = require('path'), zlib = require('zlib'), from = process.argv[2], to = path.join(__dirname, '../mod/branson/art')
const bones = JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')).bones, read = n => JSON.parse(fs.readFileSync(`${from}/${n}.json`))
const riding = (j, bone) => ({ ...j, vertices: j.vertices.map(v => [...v.slice(0, 8), [bones.indexOf(bone), 0, 0, 0], [1, 0, 0, 0]]) })   // on a bone of its own: riders in make.js
// R: a chain and its shield, from his hand (0) along x. The middle of the shield flies SPIN - its half from his middle; HAND = how far out his hand is
const SPIN = 17, HAND = 3.1, K = 5, SIDE = { sentinel: 'R', sanctum: 'L' }, FAR = SPIN - 1.6 - HAND, LEASH = 4.6
// The slack between the drum on his back and his hand [M: "the chain droops down, out of the backpack, and he's holding onto part of it"]. In both spins he holds his
// pose, so the drum's end stays at one place seen from the hand (measured in the finished moves: x along the arm, y to its left, z up), and the slack can hang on the hand's bone too
const DRUM = { spin: { R: [-1.40, -.07, 1.11], L: [-1.22, -.28, 1.31] }, twirl: { R: [-1.28, -.03, 1.24], L: [-1.54, 0, 1.24] } }, SLACK = 10   // links; K = their size (was 10 [M: half as thick], together with THICK in make.js)
const slack = (from, side, link) => { const V = [], T = [], long = .0609 * K, back = side === 'R' ? -1 : 1   // it bows out behind his arm, not through it
  const curve = s => { const P = [from, [from[0] - .1, back * s * .8, from[2] - s], [-.8, back * s * .8, -s], [0, 0, 0]], at = t => [0, 1, 2].map(k => (1 - t) ** 3 * P[0][k] + 3 * t * (1 - t) ** 2 * P[1][k] + 3 * t * t * (1 - t) * P[2][k] + t ** 3 * P[3][k])
    const p = Array.from({ length: 201 }, (_, i) => at(i / 200)), l = [0]; for (let i = 1; i < 201; i++) l.push(l[i - 1] + Math.hypot(...p[i].map((x, k) => x - p[i - 1][k]))); return { p, l } }
  let lo = 0, hi = 6; for (let i = 0; i < 40; i++) { const s = (lo + hi) / 2; curve(s).l[200] < SLACK * long ? lo = s : hi = s }   // as deep as so many links make it
  const { p, l } = curve(lo), on = d => { let i = 1; while (i < 200 && l[i] < d) i++; const f = Math.min(1, (d - l[i - 1]) / (l[i] - l[i - 1])); return p[i].map((x, k) => p[i - 1][k] + (x - p[i - 1][k]) * f) }
  const unit = a => { const n = Math.hypot(...a); return a.map(x => x / n) }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
  for (let i = 0; i < SLACK; i++) { const n = V.length, a = on(i * long), x = unit(on((i + 1) * long).map((q, k) => q - a[k])), y = unit(cross(Math.abs(x[2]) > .95 ? [0, back, 0] : [0, 0, 1], x)), z = cross(x, y)
    const q = ([u, v, w]) => { if ((SLACK - i) % 2) [v, w] = [-w, v]; return [0, 1, 2].map(k => u * x[k] + v * y[k] + w * z[k]) }   // every other link turned, and it goes on so in the chain from his hand
    for (const v of link.V) V.push([...q(v.slice(0, 3).map(k => k * K)).map((c, k) => c + a[k]), ...q(v.slice(3, 6)), .5 + v[6] / 2, v[7]])
    for (const t of link.T) T.push(t.map(k => k + n)) }
  return { V, T } }
const hang = (V, T, o) => { const n = V.length; V.push(...o.V); T.push(...o.T.map(t => t.map(k => k + n))) }
const chain = kind => { const s = read('shield_' + kind), link = read('link'), far = FAR, V = [], T = []
  for (const v of s.vertices) V.push([v[0] + far, v[1], v[2], v[3], v[4], v[5], v[6] / 2, v[7]])
  T.push(...s.triangles)
  for (let x = 0, i = 0; x < far; x += .0609 * K, i++) { const at = V.length, q = ([a, b, c]) => i % 2 ? [a, -c, b] : [a, b, c]
    for (const v of link.V) V.push([...q(v.slice(0, 3).map(k => k * K)).map((k, n) => n ? k : k + x), ...q(v.slice(3, 6)), .5 + v[6] / 2, v[7]])
    for (const t of link.T) T.push(t.map(k => k + at)) }
  hang(V, T, slack(DRUM.spin[SIDE[kind]], SIDE[kind], link))
  // and once more on a short chain: the wind-up of Q (make.js, heave), on a bone of its own
  const a = riding({ vertices: V, triangles: T }, `finger_1_${SIDE[kind]}_2`), v2 = [], t2 = []
  for (const v of s.vertices) v2.push([v[0] + LEASH, v[1], v[2], v[3], v[4], v[5], v[6] / 2, v[7]])
  t2.push(...s.triangles)
  for (let x = 0, i = 0; x < LEASH; x += .0609 * K, i++) { const at = v2.length, q = ([a, b, c]) => i % 2 ? [a, -c, b] : [a, b, c]
    for (const v of link.V) v2.push([...q(v.slice(0, 3).map(k => k * K)).map((k, n) => n ? k : k + x), ...q(v.slice(3, 6)), .5 + v[6] / 2, v[7]])
    for (const t of link.T) t2.push(t.map(k => k + at)) }
  hang(v2, t2, slack(DRUM.twirl[SIDE[kind]], SIDE[kind], link))
  const b = riding({ vertices: v2, triangles: t2 }, `eye_1_${SIDE[kind]}_1`), n = a.vertices.length
  return { vertices: [...a.vertices, ...b.vertices], triangles: [...a.triangles, ...b.triangles.map(t => t.map(k => k + n))] } }
// the aura of a shield, twice in one piece: around the one on his arm, and around the one at the end of its chain. Each on a bone of its own, make.js folds one away
const aura = kind => { const a = riding(read('aura_arm_' + kind), `finger_1_${SIDE[kind]}_1`), b = riding(read('aura_far_' + kind), `finger_1_${SIDE[kind]}_2`), n = a.vertices.length
  // Sanctum's rings on two bones more, which turn
  const { ring } = read(`aura_${kind}_marks`); for (const [part, bone] of [[a, 'finger_1_L_3'], [b, 'finger_1_R_3']]) part.vertices.forEach((v, i) => { if (ring[i]) v[8] = [bones.indexOf(bone), 0, 0, 0] })
  b.vertices.forEach(v => { v[0] += FAR }); return { vertices: [...a.vertices, ...b.vertices], triangles: [...a.triangles, ...b.triangles.map(t => t.map(k => k + n))] } }
// where the auras' middles, axles and rims are, for make.js: as the mesh has them (at, axis) and in the bone the particles hang on (rim, out)
// (that file's bones have y up: x, z, -y)
const ib = JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')).ib, by = (p, b, w) => [0, 1, 2].map(k => +(p[0] * ib[b][k] + p[2] * ib[b][4 + k] - p[1] * ib[b][8 + k] + w * ib[b][12 + k]).toFixed(3))
fs.writeFileSync(`${to}/branson_aura_marks.json`, JSON.stringify(Object.fromEntries(Object.keys(SIDE).map(kind => [kind, Object.fromEntries(['arm', 'far'].map((part, n) => {
  const m = read(`aura_${kind}_marks`)[part].map(p => [p[0] + n * FAR, p[1], p[2]]), bone = `finger_1_${SIDE[kind]}_${n + 1}`, b = bones.indexOf(bone), less = p => p.map((x, k) => x - m[0][k])
  return [part, { bone, at: m[0], axis: less(m[1]), rim: m.slice(2).map(p => by(p, b, 1)), out: m.slice(2).map(p => by(less(p), b, 0)), front: by(less(m[1]), b, 0) }] }))]))))
for (const name of ['outfit', 'head', 'arm_sentinel', 'arm_sanctum', 'aura_sentinel', 'aura_sanctum', 'chain_sentinel', 'chain_sanctum']) {
  const own = name.split('_')[1], j = name.startsWith('aura') ? aura(own) : name.startsWith('chain') ? chain(own) : name.startsWith('arm') ? riding(read(name), `lid_1_${SIDE[own]}_1`) : read(name), head = [Buffer.from([bones.length]), ...bones.flatMap(b => [Buffer.from([b.length]), Buffer.from(b, 'latin1')])], n = Buffer.alloc(8); n.writeUInt32LE(j.vertices.length, 0); n.writeUInt32LE(j.triangles.length, 4)
  const v = Buffer.alloc(j.vertices.length * 40), t = Buffer.alloc(j.triangles.length * 6)
  j.vertices.forEach((q, i) => {
    for (let k = 0; k < 8; k++) v.writeFloatLE(q[k], i * 40 + k * 4)
    const w = q[9].map(x => Math.round(x * 255)); w[0] += 255 - w.reduce((a, x) => a + x, 0); for (let k = 0; k < 4; k++) { v[i * 40 + 32 + k] = q[8][k]; v[i * 40 + 36 + k] = Math.max(0, w[k]) }
  })
  j.triangles.forEach((q, i) => q.forEach((x, k) => t.writeUInt16LE(x, i * 6 + k * 2)))
  if (name.startsWith('aura') || name.startsWith('chain')) fs.writeFileSync(`${from}/${name}.json`, JSON.stringify(j))   // for hero.html
  fs.writeFileSync(`${to}/branson_${name}.mesh`, Buffer.concat([Buffer.from('BBM1'), zlib.deflateRawSync(Buffer.concat([...head, n, v, t]), { level: 9 })])); console.log(name, j.triangles.length, 'triangles')
}
for (const k of ['sentinel', 'sanctum']) { const j = read('shield_' + k); fs.writeFileSync(`${to}/branson_shield_${k}.json`, JSON.stringify({ vertices: j.vertices, triangles: j.triangles, steel: read(`shield_${k}_steel`) })) }
for (const p of ['outfit', 'head', 'shield_sentinel', 'shield_sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/${p}_${s}.png`, `${to}/branson_${p}_${s.toLowerCase()}.png`)
// his chain (chain.py)
fs.copyFileSync(`${from}/link.json`, `${to}/branson_link.json`); for (const p of ['strip', 'wave']) fs.copyFileSync(`${from}/chain_${p}.png`, `${to}/branson_chain_${p}.png`)
for (const k of ['sentinel', 'sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/orbit_${k}_${s}.png`, `${to}/branson_orbit_${k}_${s.toLowerCase()}.png`)
for (const k of ['sentinel', 'sanctum']) for (const p of ['aura', 'mote']) fs.copyFileSync(`${from}/${p}_${k}_D.png`, `${to}/branson_${p}_${k}_d.png`)

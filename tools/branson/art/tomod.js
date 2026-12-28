// Puts Branson's fitted body and shields into the mod: node tomod.js <folder fit.py wrote>   Then: node ../make.js
// The files are his own art: in .gitignore until Muzzy says they may be public. Without them make.js uses the stand-ins.
const fs = require('fs'), path = require('path'), zlib = require('zlib'), from = process.argv[2], to = path.join(__dirname, '../mod/branson/art')
const bones = JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')).bones, read = n => JSON.parse(fs.readFileSync(`${from}/${n}.json`))
// the held shield is bigger: 1.5 times, out from its back, so the arm stays behind it [M]
const BIG = 1, LOWER = 0, ARM = { sentinel: [1.64, -.135, 4.66], sanctum: [-1.64, -.135, 4.66] }   // the middle of each forearm, standing
const bigger = kind => { const j = read('arm_' + kind), n = j.vertices.length, mid = [0, 1, 2].map(k => j.vertices.reduce((a, v) => a + v[k], 0) / n), hold = mid.map((m, k) => (m + ARM[kind][k]) / 2)
  const side = kind === 'sentinel' ? 1 : -1, DOWN = [-.3 * side * LOWER, -.23 * LOWER, -.93 * LOWER]   // down as he holds it in front of him: it grows from its top edge, not over his face [M]
  j.vertices.forEach(v => { for (let k = 0; k < 3; k++) v[k] = hold[k] + (v[k] - hold[k]) * BIG + DOWN[k] }); return j }
const riding = (j, bone) => ({ ...j, vertices: j.vertices.map(v => [...v.slice(0, 8), [bones.indexOf(bone), 0, 0, 0], [1, 0, 0, 0]]) })   // on a bone of its own: riders in make.js
// R: a chain and its shield, from his hand (0) along x. The middle of the shield flies SPIN - its half from his middle; HAND = how far out his hand is
const SPIN = 19.9, HAND = 3.1, K = 10, SIDE = { sentinel: 'R', sanctum: 'L' }
const chain = kind => { const s = read('shield_' + kind), link = read('link'), far = SPIN - 1.6 * BIG - HAND, V = [], T = []
  for (const v of s.vertices) V.push([v[0] * BIG + far, v[1] * BIG, v[2] * BIG, v[3], v[4], v[5], v[6] / 2, v[7]])
  T.push(...s.triangles)
  for (let x = 0, i = 0; x < far; x += .0609 * K, i++) { const at = V.length, q = ([a, b, c]) => i % 2 ? [a, -c, b] : [a, b, c]
    for (const v of link.V) V.push([...q(v.slice(0, 3).map(k => k * K)).map((k, n) => n ? k : k + x), ...q(v.slice(3, 6)), .5 + v[6] / 2, v[7]])
    for (const t of link.T) T.push(t.map(k => k + at)) }
  return riding({ vertices: V, triangles: T }, `finger_1_${SIDE[kind]}_2`) }
for (const name of ['outfit', 'head', 'arm_sentinel', 'arm_sanctum', 'arm_sentinel_big', 'arm_sanctum_big', 'chain_sentinel', 'chain_sanctum']) {
  const own = name.split('_')[1], j = name.endsWith('_big') ? riding(bigger(own), `finger_1_${SIDE[own]}_1`) : name.startsWith('chain') ? chain(own) : read(name), head = [Buffer.from([bones.length]), ...bones.flatMap(b => [Buffer.from([b.length]), Buffer.from(b, 'latin1')])], n = Buffer.alloc(8); n.writeUInt32LE(j.vertices.length, 0); n.writeUInt32LE(j.triangles.length, 4)
  const v = Buffer.alloc(j.vertices.length * 40), t = Buffer.alloc(j.triangles.length * 6)
  j.vertices.forEach((q, i) => {
    for (let k = 0; k < 8; k++) v.writeFloatLE(q[k], i * 40 + k * 4)
    const w = q[9].map(x => Math.round(x * 255)); w[0] += 255 - w.reduce((a, x) => a + x, 0); for (let k = 0; k < 4; k++) { v[i * 40 + 32 + k] = q[8][k]; v[i * 40 + 36 + k] = Math.max(0, w[k]) }
  })
  j.triangles.forEach((q, i) => q.forEach((x, k) => t.writeUInt16LE(x, i * 6 + k * 2)))
  if (name.endsWith('_big') || name.startsWith('chain')) fs.writeFileSync(`${from}/${name}.json`, JSON.stringify(j))   // for hero.html
  fs.writeFileSync(`${to}/branson_${name}.mesh`, Buffer.concat([Buffer.from('BBM1'), zlib.deflateRawSync(Buffer.concat([...head, n, v, t]), { level: 9 })])); console.log(name, j.triangles.length, 'triangles')
}
for (const k of ['sentinel', 'sanctum']) { const j = read('shield_' + k); fs.writeFileSync(`${to}/branson_shield_${k}.json`, JSON.stringify({ vertices: j.vertices, triangles: j.triangles, steel: read(`shield_${k}_steel`) })) }
for (const p of ['outfit', 'head', 'shield_sentinel', 'shield_sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/${p}_${s}.png`, `${to}/branson_${p}_${s.toLowerCase()}.png`)
// his chain (chain.py)
fs.copyFileSync(`${from}/link.json`, `${to}/branson_link.json`); for (const p of ['strip', 'wave']) fs.copyFileSync(`${from}/chain_${p}.png`, `${to}/branson_chain_${p}.png`)
for (const k of ['sentinel', 'sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/orbit_${k}_${s}.png`, `${to}/branson_orbit_${k}_${s.toLowerCase()}.png`)
for (const p of ['shield_sentinel', 'shield_sanctum']) fs.copyFileSync(`${from}/${p}_dim_D.png`, `${to}/branson_${p}_dim_d.png`)

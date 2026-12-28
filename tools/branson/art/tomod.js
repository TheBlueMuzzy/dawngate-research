// Puts Branson's fitted body and shields into the mod: node tomod.js <folder fit.py wrote>   Then: node ../make.js
// The files are his own art: in .gitignore until Muzzy says they may be public. Without them make.js uses the stand-ins.
const fs = require('fs'), path = require('path'), zlib = require('zlib'), from = process.argv[2], to = path.join(__dirname, '../mod/branson/art')
const bones = JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')).bones, read = n => JSON.parse(fs.readFileSync(`${from}/${n}.json`))
// the held shield is bigger: 1.5 times, out from its back, so the arm stays behind it [M]
const BIG = 1.5, ARM = { sentinel: [1.64, -.135, 4.66], sanctum: [-1.64, -.135, 4.66] }   // the middle of each forearm, standing
const bigger = kind => { const j = read('arm_' + kind), n = j.vertices.length, mid = [0, 1, 2].map(k => j.vertices.reduce((a, v) => a + v[k], 0) / n), hold = mid.map((m, k) => (m + ARM[kind][k]) / 2)
  j.vertices.forEach(v => { for (let k = 0; k < 3; k++) v[k] = hold[k] + (v[k] - hold[k]) * BIG }); return j }
for (const name of ['outfit', 'head', 'arm_sentinel', 'arm_sanctum', 'arm_sentinel_big', 'arm_sanctum_big']) {
  const j = name.endsWith('_big') ? bigger(name.slice(4, -4)) : read(name), head = [Buffer.from([bones.length]), ...bones.flatMap(b => [Buffer.from([b.length]), Buffer.from(b, 'latin1')])], n = Buffer.alloc(8); n.writeUInt32LE(j.vertices.length, 0); n.writeUInt32LE(j.triangles.length, 4)
  const v = Buffer.alloc(j.vertices.length * 40), t = Buffer.alloc(j.triangles.length * 6)
  j.vertices.forEach((q, i) => {
    for (let k = 0; k < 8; k++) v.writeFloatLE(q[k], i * 40 + k * 4)
    const w = q[9].map(x => Math.round(x * 255)); w[0] += 255 - w.reduce((a, x) => a + x, 0); for (let k = 0; k < 4; k++) { v[i * 40 + 32 + k] = q[8][k]; v[i * 40 + 36 + k] = Math.max(0, w[k]) }
  })
  j.triangles.forEach((q, i) => q.forEach((x, k) => t.writeUInt16LE(x, i * 6 + k * 2)))
  if (name.endsWith('_big')) fs.writeFileSync(`${from}/${name}.json`, JSON.stringify(j))   // for hero.html
  fs.writeFileSync(`${to}/branson_${name}.mesh`, Buffer.concat([Buffer.from('BBM1'), zlib.deflateRawSync(Buffer.concat([...head, n, v, t]), { level: 9 })])); console.log(name, j.triangles.length, 'triangles')
}
for (const k of ['sentinel', 'sanctum']) { const j = read('shield_' + k); fs.writeFileSync(`${to}/branson_shield_${k}.json`, JSON.stringify({ vertices: j.vertices, triangles: j.triangles, steel: read(`shield_${k}_steel`) })) }
for (const p of ['outfit', 'head', 'shield_sentinel', 'shield_sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/${p}_${s}.png`, `${to}/branson_${p}_${s.toLowerCase()}.png`)
// his chain (chain.py)
fs.copyFileSync(`${from}/link.json`, `${to}/branson_link.json`); for (const p of ['strip', 'wave']) fs.copyFileSync(`${from}/chain_${p}.png`, `${to}/branson_chain_${p}.png`)
for (const k of ['sentinel', 'sanctum']) for (const s of 'DNS') fs.copyFileSync(`${from}/orbit_${k}_${s}.png`, `${to}/branson_orbit_${k}_${s.toLowerCase()}.png`)
for (const p of ['shield_sentinel', 'shield_sanctum']) fs.copyFileSync(`${from}/${p}_dim_D.png`, `${to}/branson_${p}_dim_d.png`)

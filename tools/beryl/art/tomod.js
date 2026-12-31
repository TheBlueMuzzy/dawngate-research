// Puts Beryl's body and gauntlets into the mod: node tomod.js <work folder> [mod art folder]
// Her mesh goes into a packed file of our own (the bought head and hair must not lie about as open 3D files);
// Then run gauntlet_colours.py: it cuts the gauntlets' crystals out, one set per aura (mod.json uses those).
// the .mesh files are in .gitignore, the textures are public. The launcher reads them in setup/skins/newbody.go.
const fs = require('fs'), path = require('path'), zlib = require('zlib'), work = process.argv[2], to = process.argv[3] || path.join(__dirname, '../mod/beryl/art')
const bones = JSON.parse(fs.readFileSync(work + '/src/sculptor.json')).bones
for (const [from, name] of [['body', 'beryl_body'], ['gauntlet', 'beryl_gauntlet']]) {
  const j = JSON.parse(fs.readFileSync(`${work}/art/${from}.json`)), head = [Buffer.from([bones.length]), ...bones.flatMap(b => [Buffer.from([b.length]), Buffer.from(b, 'latin1')])]
  const n = Buffer.alloc(8); n.writeUInt32LE(j.vertices.length, 0); n.writeUInt32LE(j.triangles.length, 4)
  const v = Buffer.alloc(j.vertices.length * 40), t = Buffer.alloc(j.triangles.length * 6)
  j.vertices.forEach((q, i) => {
    for (let k = 0; k < 8; k++) v.writeFloatLE(k > 5 ? Math.min(1, Math.max(0, q[k])) : q[k], i * 40 + k * 4)
    const b = Array.isArray(q[8]) ? q[8] : [q[8], 0, 0, 0], w = (q[9] || [1, 0, 0, 0]).map(x => Math.round(x * 255)); w[0] += 255 - w.reduce((a, x) => a + x, 0)
    for (let k = 0; k < 4; k++) { v[i * 40 + 32 + k] = b[k] || 0; v[i * 40 + 36 + k] = Math.max(0, w[k] || 0) }
  })
  j.triangles.forEach((q, i) => q.forEach((x, k) => t.writeUInt16LE(x, i * 6 + k * 2)))
  fs.writeFileSync(`${to}/${name}.mesh`, Buffer.concat([Buffer.from('BBM1'), zlib.deflateRawSync(Buffer.concat([...head, n, v, t]), { level: 9 })]))
  for (const s of 'DNS') fs.copyFileSync(`${work}/art/${from}_${s}.png`, `${to}/${name}_${s.toLowerCase()}.png`)
  console.log(name, j.vertices.length, 'corners', j.triangles.length, 'triangles', fs.statSync(`${to}/${name}.mesh`).size, 'bytes')
}

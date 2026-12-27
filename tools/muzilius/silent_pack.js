// Makes zz_Muzilius.snap: silent copies of the effects Muzilius borrows (Muzzy's OK, 2026-12-26). Laptop only.
// node tools/muzilius/silent_pack.js "<v1.4>/Dawngate-Data/client/Dawngate/game/Data" <where to write it>
// Goes in that same Data folder; the game reads it at its next start. To undo: delete zz_Muzilius.snap there.
// The copies take the names of debug effects that no script of the game uses, so the real shapers keep their sound.
const fs = require('fs'), [,, data, out] = process.argv
const COPIES = {
  debug_outlaw_counter01: 'dreamer_nightmare_AOE_effect',
  debug_outlaw_counter02: 'SnowQueen_R_SlowZone',
  debug_outlaw_counter03: 'desecrator_default_ult_zombie_AOE_effect',
  debug_outlaw_counter04: 'golem_default_ult_projectile_impact_effect',
}
const b = fs.readFileSync(data + '/AssetData.snap'), path = n => 'AssetData/Binary/' + n + '.ServerEventDef.bin'
function unpack(s) {
  let p = 0, n = 0, shift = 0, q = 0
  for (;;) { const c = s[p++]; n |= (c & 127) << shift; if (c < 128) break; shift += 7 }
  const o = Buffer.alloc(n)
  while (p < s.length) {
    const t = s[p++], kind = t & 3
    let len = (t >> 2) + 1, back
    if (kind === 0) {
      if (len > 60) { const x = len - 60; len = s.readUIntLE(p, x) + 1; p += x }
      s.copy(o, q, p, p + len); p += len; q += len; continue
    }
    if (kind === 1) { len = ((t >> 2) & 7) + 4; back = ((t >> 5) << 8) | s[p++] }
    else { const x = kind === 2 ? 2 : 4; back = s.readUIntLE(p, x); p += x }
    for (let i = 0; i < len; i++, q++) o[q] = o[q - back]
  }
  return o
}
// Snappy without any squeezing: the size, then one plain run
function pack(d) {
  const size = []; let n = d.length
  while (n > 127) { size.push(n & 127 | 128); n >>= 7 }
  size.push(n)
  return Buffer.concat([Buffer.from(size), Buffer.from([61 << 2, (d.length - 1) & 255, (d.length - 1) >> 8]), d])
}
const count = b.readUInt32LE(8), names = b.length - b.readUInt32LE(12), toc = names - count * 32, all = {}
for (let i = 0; i < count; i++) {
  const from = names + b.readUInt32LE(toc + i * 32)
  all[b.toString('latin1', from, b.indexOf(0, from))] = b.subarray(b.readUInt32LE(toc + i * 32 + 24)).subarray(0, b.readUInt32LE(toc + i * 32 + 8))
}
// an effect: 32 bytes (sounds at 4, pictures at 12), 24 bytes per sound + its names, then 180 bytes per picture + its names
function silent(d) {
  if (d.readUInt32LE(4) !== 1 || d.readUInt32LE(12) !== 1) throw Error('not one sound and one picture')
  let end = 56
  for (const place of [36, 44]) if (d.readUInt32LE(place)) end = d.indexOf(0, end) + 1
  const o = Buffer.concat([d.subarray(0, 32), d.subarray(end)])
  o.writeUInt32LE(0, 0); o.writeUInt32LE(0, 4)
  if (o.length < 212) throw Error('cut too much')
  return o
}
const files = Object.keys(COPIES).sort().map(n => {
  if (!all[path(n)]) throw Error('the game has no ' + n)
  const raw = silent(unpack(all[path(COPIES[n])]))
  return { n: path(n), raw: raw.length, body: pack(raw) }
})
const head = Buffer.alloc(32), rows = [], list = []; let at = 32, nameAt = 0
for (const f of files) {
  const row = Buffer.alloc(32), name = Buffer.from(f.n + String.fromCharCode(0), 'latin1')
  row.writeUInt32LE(nameAt, 0); row.writeUInt32LE(f.raw, 4); row.writeUInt32LE(f.body.length, 8); row.writeUInt32LE(at, 24)
  rows.push(row); list.push(name); at += f.body.length; nameAt += name.length
}
b.copy(head, 0, 0, 8); head.writeUInt32LE(files.length, 8); head.writeUInt32LE(nameAt, 12)
fs.writeFileSync(out, Buffer.concat([head, ...files.map(f => f.body), ...rows, ...list]))
console.log('wrote', out, files.length, 'effects')

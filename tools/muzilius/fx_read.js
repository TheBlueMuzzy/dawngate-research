// What an effect of the game really is: the pictures it shows and the sounds it plays (read from AssetData.snap).
// node tools/muzilius/fx_read.js "<v1.4>/Dawngate-Data/client/Dawngate/game/Data/AssetData.snap" "explo|impact" [silent]
// Pack: header 32 bytes (count at 8, size of the names at 12), then the files (Snappy), then 32 bytes per file
// (name, raw size, packed size, 0, 0, 0, place, 0), then the names.
const b = require('fs').readFileSync(process.argv[2]), want = new RegExp(process.argv[3] || '.', 'i'), silentOnly = process.argv[4] === 'silent'
function unpack(s) {
  let p = 0, n = 0, shift = 0, q = 0
  for (;;) { const c = s[p++]; n |= (c & 127) << shift; if (c < 128) break; shift += 7 }
  const out = Buffer.alloc(n)
  while (p < s.length) {
    const t = s[p++], kind = t & 3
    let len = (t >> 2) + 1, back
    if (kind === 0) {
      if (len > 60) { const x = len - 60; len = s.readUIntLE(p, x) + 1; p += x }
      s.copy(out, q, p, p + len); p += len; q += len; continue
    }
    if (kind === 1) { len = ((t >> 2) & 7) + 4; back = ((t >> 5) << 8) | s[p++] }
    else { const x = kind === 2 ? 2 : 4; back = s.readUIntLE(p, x); p += x }
    for (let i = 0; i < len; i++, q++) out[q] = out[q - back]
  }
  return out
}
const count = b.readUInt32LE(8), names = b.length - b.readUInt32LE(12), toc = names - count * 32
for (let i = 0; i < count; i++) {
  const o = toc + i * 32, from = names + b.readUInt32LE(o), name = b.toString('latin1', from, b.indexOf(0, from))
  const m = name.match(/([^/]+)\.ServerEventDef\.bin$/)
  if (!m || !want.test(m[1])) continue
  const at = b.readUInt32LE(o + 24), text = unpack(b.subarray(at, at + b.readUInt32LE(o + 8))).toString('latin1')
  const words = [...text.matchAll(/[ -~]{4,}/g)].map(x => x[0]), sounds = words.filter(x => /^(Play|Stop|Set)_/.test(x))
  if (silentOnly && sounds.length) continue
  console.log(m[1], '| sound:', sounds.join(', ') || 'none', '| shows:', words.filter(x => !sounds.includes(x)).join(', '))
}

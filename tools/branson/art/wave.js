// The see-through wave of Bulwark's taunt: a bright edge that fades towards the middle, with two thin lines inside. node art/wave.js
// White, its shape in the alpha; the edge lies at 0.46 of the width, as ring_edge.png has it
const fs = require('fs'), path = require('path'), zlib = require('zlib'), N = 512, rows = []
const line = (r, at, wide) => Math.exp(-(((r - at) / wide) ** 2))
for (let y = 0; y < N; y++) { const row = Buffer.alloc(1 + N * 4); for (let x = 0; x < N; x++) { const r = Math.hypot(x + .5 - N / 2, y + .5 - N / 2) / N
  const a = r > .49 ? 0 : line(r, .46, .008) + .32 * line(r, .405, .005) + .18 * line(r, .355, .004) + (r < .46 ? .3 * Math.max(0, (r - .22) / .24) ** 2 : 0)
  row.set([255, 255, 255, Math.round(255 * Math.min(1, a))], 1 + x * 4) } rows.push(row) }
const crc = b => { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c & 1 ? (c >>> 1) ^ 0xEDB88320 : c >>> 1 } return ~c >>> 0 }
const chunk = (t, d) => { const l = Buffer.alloc(4), e = Buffer.alloc(4), b = Buffer.concat([Buffer.from(t), d]); l.writeUInt32BE(d.length); e.writeUInt32BE(crc(b)); return Buffer.concat([l, b, e]) }
const head = Buffer.alloc(13); head.writeUInt32BE(N, 0); head.writeUInt32BE(N, 4); head.set([8, 6, 0, 0, 0], 8)
fs.writeFileSync(path.join(__dirname, '../mod/branson/art/taunt_wave.png'), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(Buffer.concat(rows))), chunk('IEND', Buffer.alloc(0))]))

// The icon studio: node serve.js <Beryl's work folder> <Branson's fitted art folder>, then http://127.0.0.1:5397/ and press Save all
// It draws both shapers' portraits and ability icons from their real models and writes them into the mods' art folders.
const f = require('fs'), p = require('path'), [, , W, B] = process.argv, mods = { beryl: p.join(__dirname, '../beryl/mod/beryl/art'), branson: p.join(__dirname, '../branson/mod/branson/art') }
const inside = (dir, name) => { const at = p.join(dir, name); return at.startsWith(p.join(dir, p.sep)) || at.startsWith(dir + p.sep) ? at : null }
require('http').createServer((q, r) => {
  const u = decodeURI(q.url.split('?')[0]), [, a, ...rest] = u.split('/'), tail = rest.join('/')
  if (q.method === 'POST' && mods[a] && /^[a-z0-9_]+\.png$/.test(tail)) { const c = []; q.on('data', d => c.push(d)); q.on('end', () => { f.writeFileSync(p.join(mods[a], tail), Buffer.concat(c)); r.end('ok') }); return }
  const at = u === '/' ? p.join(__dirname, 'icons.html') : a === 'mod' ? inside(mods[rest[0]] || mods.beryl, rest.slice(1).join('/')) : a === 'branson' ? inside(B, tail) : inside(W, u.slice(1))
  if (!at) { r.writeHead(404); return r.end() }
  f.readFile(at, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': /js$/.test(u) ? 'text/javascript' : u === '/' ? 'text/html' : 'application/octet-stream' }); r.end(b) })
}).listen(5397, '127.0.0.1')

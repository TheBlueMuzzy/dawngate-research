// Look at him: node serve.js <Beryl's work folder> <his fitted art folder>, then http://127.0.0.1:5398/hero.html
const f = require('fs'), p = require('path'), [, , W, B] = process.argv
require('http').createServer((q, r) => { const u = decodeURI(q.url.split('?')[0]), at = u === '/hero.html' ? p.join(__dirname, 'hero.html') : u.startsWith('/branson/') ? p.join(B, u.slice(9)) : p.join(W, u)
  f.readFile(at, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': u.endsWith('js') ? 'text/javascript' : u.endsWith('html') ? 'text/html' : 'application/octet-stream' }); r.end(b) }) }).listen(5398, '127.0.0.1')

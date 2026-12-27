// Pushes Muzilius's scripts, as they are now, into the running match: node tools/muzilius/live.js
// It writes live.lua; the match host reads that file every 2 seconds (Start-Server.ini of C:/Games/Muzilius-Dev/game,
// test_lua) and swaps the new code in once. Pillars already standing keep the old numbers where they copied them.
// NOT live (needs a launcher restart): mod.json (colours, drawn sizes, texts), icons, and what the player's own game
// reads from the scripts: the aiming circle, the range and the aim snapping (modifier_Muzilius_Q_Aim).
// A typing mistake can't hurt: the whole file is then refused and the match keeps the code it had.
const fs = require('fs'), path = require('path'), dir = process.argv[2] || path.join(__dirname, 'mod/muzilius/scripts')
const names = fs.readdirSync(dir).filter(f => f.endsWith('.lua')).map(f => f.slice(0, -4)).sort()  // ability_ first
const texts = names.map(n => fs.readFileSync(path.join(dir, n + '.lua'), 'utf8').replace(/\r\n/g, '\n'))
const version = require('crypto').createHash('sha1').update(texts.join('\0')).digest('hex').slice(0, 8)
const out = `-- MADE BY tools/muzilius/live.js, don't edit: Muzilius's scripts for a running match
if muzilius_live == "${version}" then return "" end
for _, name in ipairs{ ${names.map(n => `"${n}"`).join(', ')} } do
  if type( _G[ name ] ) ~= "table" and name == "modifier_Muzilius_Passive" then return "" end  -- no Muzilius in this match (yet)
end
local realRequire, realCreate, realRegister = require, nAbility.create, nAbility.RegisterAbility
local current
require = function() end
nAbility.create = function() return _G[ current ] end  -- the same table again, with new contents
nAbility.RegisterAbility = function() end
local fine, err = pcall( function()
${names.map((n, i) => `current = "${n}"\nif type( _G[ current ] ) == "table" then ( function()\n${texts[i]}\nend )() end  -- a script added since the match began waits for the restart`).join('\n')}
end )
require, nAbility.create, nAbility.RegisterAbility = realRequire, realCreate, realRegister
muzilius_live = "${version}"
return "muzilius live ${version}: " .. ( fine and "in" or "ERROR " .. tostring( err ) )
`
const to = process.argv[3] || path.join(__dirname, 'live.lua')  // (the two arguments are for hosttest/livetest.js)
fs.writeFileSync(to + '.new', out); fs.renameSync(to + '.new', to)  // never half a file
console.log('live version', version)
// did the running match take it? (it reads every 2 s and writes the answer in its log)
if (!process.argv[3]) (async () => {
  const hosts = 'C:/Games/Muzilius-Dev/game/Dawngate-Data/logs/hosts'
  const logs = fs.readdirSync(hosts).map(d => `${hosts}/${d}/dgsim.log`).filter(f => fs.existsSync(f))
  for (let i = 0; i < 12; i++) {
    for (const f of logs) {
      const size = fs.statSync(f).size, from = Math.max(0, size - 4e6), b = Buffer.alloc(size - from), h = fs.openSync(f, 'r')
      fs.readSync(h, b, 0, b.length, from); fs.closeSync(h)
      const line = b.toString('latin1').split('\n').filter(l => l.includes('muzilius live ' + version)).pop()
      if (line) return console.log('the match says:', line.trim())
    }
    await new Promise(r => setTimeout(r, 500))
  }
  console.log('no answer in 6 s: no match running, or a typing mistake (look for "test_lua" + "FAILED" in', hosts + ')')
})()

// Writes the pillar's own animations: node art/anims.js -> mod/beryl/art/pillar_moves.json
// The launcher makes the game's files of them (skins/newanims.go); scripts play them as beryl_pillar_<aura>_<name>.
// A move key: seconds, x, y, z in metres. A tilt key: seconds, degrees about x and about y. 0, 0 = straight up.
const fs = require('fs'), path = require('path')
const r = v => +v.toFixed(4)
// gearing up: 3 s, from a hum to a hard rattle, a little off the ground at the end
const shake = { length: 3, loop: false, move: [], tilt: [] }
for (let i = 0; i <= 90; i++) {
  const t = i / 30, f = t / 3, much = 0.35 + 0.65 * f * f, a = i * 2.4 // 2.4 of a turn's 6.28 per step: it never swings evenly
  const on = i === 0 ? 0 : 1
  shake.move.push([r(t), r(on * much * 0.27 * Math.cos(a)), r(on * much * 0.27 * Math.sin(a * 1.3)), r(on * (0.5 * f * f * f + much * 0.14 * Math.sin(a * 1.7)))])
  shake.tilt.push([r(t), r(on * much * 5 * Math.sin(a * 1.1)), r(on * much * 5 * Math.cos(a * 0.9))])
}
// take-off: a short squat, then up and out of the picture, faster and faster
const launch = { length: 0.7, loop: false, move: [[0, 0, 0, 0], [0.06, 0, 0, -0.2], [0.1, 0, 0, -0.2]] }
for (let i = 1; i <= 18; i++) launch.move.push([r(0.1 + 0.6 * i / 18), 0, 0, r(-0.2 + 50 * Math.pow(i / 18, 2.2))])
const all = { idle: { length: 1, loop: true }, death: { length: 1, loop: false }, shake, launch }
fs.writeFileSync(path.join(__dirname, '../mod/beryl/art/pillar_moves.json'), JSON.stringify(all))
console.log(Object.entries(all).map(([k, v]) => k + ' ' + v.length + ' s').join(', '))

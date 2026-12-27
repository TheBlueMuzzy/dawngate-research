// Every picture (effect) the game really has, about 3,300, also the ones only used by animations and not by ability scripts.
// node tools/muzilius/fx_all.js "<v1.4>/Dawngate-Data/client/Dawngate/game/Data/AssetData.snap" "desecrator|ring"
// fx_names.js = the names used by the ability scripts.
const fs = require('fs')
const text = fs.readFileSync(process.argv[2]).toString('latin1')
const want = new RegExp(process.argv[3] || '.', 'i')
const names = new Set([...text.matchAll(/AssetData\/Binary\/([A-Za-z0-9_]+)\.ServerEventDef\.bin/g)].map(m => m[1]))
console.log([...names].filter(n => want.test(n)).sort().join('\n'))

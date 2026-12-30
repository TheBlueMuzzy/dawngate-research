// the test copy only: the reach and the fold-in last long enough for a picture
const f='C:/Games/Branson-Test/mods/branson/mod.json',fs=require('fs'),m=JSON.parse(fs.readFileSync(f,'utf8')),v=m.newShaper.moves;let n=0
for(const k of Object.keys(v)){if(k.startsWith('reach')){v[k].length=9;n++}if(k.startsWith('tuck_')){v[k].keys.forEach(q=>q.at*=20);v[k].length*=20;n++}}
fs.writeFileSync(f,JSON.stringify(m,null,1));console.log('slowed',n)

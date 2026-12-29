// makes test poses of the resting arm: node variants.js  (make.js is put back by variants.sh)
const fs=require('fs'),p='C:/Users/joebr/Documents/dev/research/dawngate/tools/branson/make.js'
let b=fs.readFileSync(p,'utf8'); const a='  riders,'; if(b.split(a).length!==2)throw 1
b=b.replace("point: OUT }]]))","point: OUT }], ...process.env.VAR.split(';').map((v,i)=>{const [r,ux,uy,uz,fx,fy,fz]=v.split(',').map(Number);return ['stand_t'+i,{from:'guardian',anim:'guardian_w_idle1',mirror:true,loop:true,blendIn:0,point:{...low('sentinel',LOW.stand),...low('sanctum',[[ux,uy,uz],[fx,fy,fz]])},roll:rolled('sanctum',r)}]})]))")
if(!b.includes('stand_t'))throw 2
fs.writeFileSync(p,b)

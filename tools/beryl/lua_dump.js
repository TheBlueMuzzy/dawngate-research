const path=require('path');const pkg=process.argv[2],out=process.argv[3];
process.argv=[process.argv[0],process.argv[1],pkg,'zzzznothing','all'];
const res=require(path.resolve(process.env.FX));const fs=require('fs');let n=0;
for(const {r} of res){const s=r.toString('latin1');
 const names=[...s.matchAll(/(?:ability|modifier)_[A-Za-z0-9_]+/g)].map(x=>x[0]);
 const f=names[0]||'lib';let k=f,i=1;while(fs.existsSync(path.join(out,k+'.luac')))k=f+'~'+(i++);
 fs.writeFileSync(path.join(out,k+'.luac'),r);n++}
console.log(n)

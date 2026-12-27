// Lists every picture, object and model name in the game's own scripts, for borrowing in one_pillar.lua.
// node tools/muzilius/fx_names.js <v1.4>/Dawngate-Data/host/Dawngate/game/Data/ServerData.package "desecrator|ring" all
// Without "all": the text inside the scripts whose name matches.
const fs=require('fs'),zlib=require('zlib');const b=fs.readFileSync(process.argv[2]);
const cnt=b.readUInt32LE(36),ioff=b.readUInt32LE(64)||b.readUInt32LE(40),isz=b.readUInt32LE(44);
let o=ioff;const flags=b.readUInt32LE(o);o+=4;const c={};for(const [k,bit] of [['type',1],['group',2],['hi',4]])if(flags&bit){c[k]=b.readUInt32LE(o);o+=4}
function refpack(s){let p=0;const h=s.readUInt16BE(0);p=2;if(h&0x0100)p+=(h&0x8000)?4:3;let n;if(h&0x8000){n=s.readUInt32BE(p);p+=4}else{n=s.readUIntBE(p,3);p+=3}
const d=Buffer.alloc(n);let q=0;while(p<s.length){const a=s[p++];let lit,len=0,off=0;
if(a<0x80){const e=s[p++];lit=a&3;len=((a&0x1c)>>2)+3;off=((a&0x60)<<3)+e+1}
else if(a<0xc0){const e=s[p++],f=s[p++];lit=e>>6;len=(a&0x3f)+4;off=((e&0x3f)<<8)+f+1}
else if(a<0xe0){const e=s[p++],f=s[p++],g=s[p++];lit=a&3;len=((a&0x0c)<<6)+g+5;off=((a&0x10)<<12)+(e<<8)+f+1}
else if(a<0xfc)lit=((a&0x1f)<<2)+4;else lit=a&3;
for(let i=0;i<lit;i++)d[q++]=s[p++];for(let i=0;i<len;i++){d[q]=d[q-off];q++}if(a>=0xfc)break}return d}
const res=[];let bad=0;
for(let i=0;i<cnt;i++){const t='type' in c?c.type:(o+=4,b.readUInt32LE(o-4));if(!('group' in c))o+=4;if(!('hi' in c))o+=4;o+=4;
const off=b.readUInt32LE(o),z=b.readUInt32LE(o+4)&0x7fffffff,m=b.readUInt32LE(o+8),comp=b.readUInt16LE(o+12);o+=16;
let r=b.subarray(off,off+z);try{if(comp)r=(r[0]===0x78&&comp!==0xffff)?zlib.inflateSync(r):refpack(r)}catch(e){bad++;continue}res.push({t,r})}
console.error('entries',cnt,'failed',bad);module.exports=res;
const want=new RegExp(process.argv[3],'i');
if(process.argv[4]==='all'){const all=new Set();for(const {r} of res)for(const m of r.toString('latin1').matchAll(/[A-Za-z0-9_]{4,70}\.(?:ServerEventDef|effdir|Noun)/g))all.add(m[0]);const l=[...all].sort();console.log(l.length,'names');console.log(l.filter(x=>want.test(x)).join('\n'))}
else for(const {r} of res){const s=r.toString('latin1');if(want.test(s.slice(0,200))||new RegExp('@[^\\0]*('+process.argv[3]+')','i').test(s.slice(0,300))){console.log('---',s.match(/[\x20-\x7e]{6,}/)?.[0],r.length);console.log([...s.matchAll(/[\x20-\x7e]{3,}/g)].map(x=>x[0]).join(' | ').slice(0,2500))}}

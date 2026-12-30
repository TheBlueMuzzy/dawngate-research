// node twist.js [own] [branson_tuck_sanctum: that move moment by moment]: how far each arm joint is twisted around the arm, against how the mesh was bound
const fs=require('fs'), A='C:/Games/Branson-Art/work/art/', m=JSON.parse(fs.readFileSync(A+(process.argv[2]||'own')+'.json')), sk=JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')), names=m.bones, par=m.parents
const mul=(a,b)=>{const o=Array(16).fill(0);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[i*4+j]+=a[i*4+k]*b[k*4+j];return o}
const mat=([x,y,z,qx,qy,qz,qw])=>[1-2*(qy*qy+qz*qz),2*(qx*qy+qz*qw),2*(qx*qz-qy*qw),0,2*(qx*qy-qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz+qx*qw),0,2*(qx*qz+qy*qw),2*(qy*qz-qx*qw),1-2*(qx*qx+qy*qy),0,x,y,z,1]
const world=(fr,i)=>{let w=mat(fr.bones[i]);for(let p=par[i];p>=0;p=par[p])w=mul(w,mat(fr.bones[p]));return w}
const inv3=w=>{const o=Array(16).fill(0);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*4+j]=w[j*4+i];o[15]=1;return o}
const bindOf=n=>{const ib=sk.ib[sk.bones.indexOf(n)];return inv3(ib)}   // turn only
const pos=n=>{const ib=sk.ib[sk.bones.indexOf(n)];const t=[0,1,2].map(k=>-(ib[12]*ib[k*4]+ib[13]*ib[k*4+1]+ib[14]*ib[k*4+2]));return t}
const chain=S=>['clavicle_1_','arm_1_','arm_2_','arm_3_'].map(k=>k+S+'_1')
// skin turn of a bone: bind^-1 * world. Relative turn child against parent, its part around the child's own bind axis
const skin=(fr,n)=>mul(inv3(bindOf(n)),(()=>{const w=world(fr,names.indexOf(n));w[12]=w[13]=w[14]=0;return w})())
const twist=(R,a)=>{const w=Math.sqrt(Math.max(0,1+R[0]+R[5]+R[10]))/2;let q;if(w>1e-3)q=[(R[6]-R[9])/(4*w),(R[8]-R[2])/(4*w),(R[1]-R[4])/(4*w)];else return 180;let d=2*Math.atan2(q[0]*a[0]+q[1]*a[1]+q[2]*a[2],w)*180/Math.PI;return d>180?d-360:d<-180?d+360:d}
for(const a of m.animations){if(!/branson/.test(a.name)||/_\d+$/.test(a.name))continue;const out=[];for(const S of 'RL'){const c=chain(S);for(let i=1;i<4;i++){const p=pos(c[i]),up=pos(c[i-1]);const nxt=i<3?pos(c[i+1]):null;const v=(nxt||p).map((x,k)=>x-(nxt?p:up)[k]),l=Math.hypot(...v),ax=v.map(x=>x/l);const t=a.frames.map(f=>twist(mul(skin(f,c[i]),inv3(skin(f,c[i-1]))),ax));out.push(process.argv[3]===a.name?c[i].slice(0,7)+' '+t.map(x=>x.toFixed(0)).join(' '):c[i].slice(0,7)+' '+Math.min(...t).toFixed(0)+'..'+Math.max(...t).toFixed(0))}}
 console.log(a.name.replace('branson_','').padEnd(16),out.join(' | '))}

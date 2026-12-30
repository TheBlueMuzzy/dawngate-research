// swing of hips and chest over a run cycle, degrees from end to end (these exports have y up): turn seen from above, tilt side to side. node hips.js
const fs=require('fs'),A='C:/Games/Branson-Art/work/art/',S=JSON.parse(fs.readFileSync('C:/Games/Beryl-Dev/art/work/src/sculptor.json')),names=S.bones
const mul=(a,b)=>{const o=Array(16).fill(0);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[i*4+j]+=a[i*4+k]*b[k*4+j];return o}
const mat=([x,y,z,qx,qy,qz,qw])=>[1-2*(qy*qy+qz*qz),2*(qx*qy+qz*qw),2*(qx*qz-qy*qw),0,2*(qx*qy-qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz+qx*qw),0,2*(qx*qz+qy*qw),2*(qy*qz-qx*qw),1-2*(qx*qx+qy*qy),0,x,y,z,1]
const span=v=>(Math.max(...v)-Math.min(...v)).toFixed(1).padStart(5)
if(process.argv[2])console.log(names.map((n,i)=>n+'<'+(names[(S.parents||S.parent||S.par||[])[i]]||'-')).filter(n=>/spine|cloth|leg_1|head|earring|clav/.test(n)).join(' '))
for(const f of ['moves','own']){const m=JSON.parse(fs.readFileSync(A+f+'.json')),par=m.parents||S.parents,nm=m.bones||names
 for(const a of m.animations.filter(a=>/run|walk/.test(a.name)&&a.frames.length>5)){const W=(q,i)=>{let w=mat(q.bones[i]);for(let p=par[i];p>=0;p=par[p])w=mul(w,mat(q.bones[p]));return w},P=(q,b)=>W(q,nm.indexOf(b)).slice(12,15),o=[]
  for(const [lab,r,l] of [['hips','leg_1_R_1','leg_1_L_1'],['chest','arm_1_R_1','arm_1_L_1']]){const t=[],s=[];for(const q of a.frames){const x=P(q,r),y=P(q,l),d=[0,1,2].map(k=>x[k]-y[k]);let v=Math.atan2(d[2],d[0])*57.3;if(t.length)while(v-t[0]>180)v-=360;if(t.length)while(v-t[0]<-180)v+=360;t.push(v);s.push(Math.asin(d[1]/Math.hypot(...d))*57.3)}o.push(lab+': turn'+span(t)+' tilt'+span(s))}
  const root=a.frames.map(q=>P(q,'spine_1_C_1'));console.log(f.padEnd(6),a.name.padEnd(26),(''+a.length).slice(0,5).padEnd(6),o.join(' | '),'| bob',span(root.map(p=>p[1]*100)),'sway',span(root.map(p=>p[0]*100)),'(units/100)')}}

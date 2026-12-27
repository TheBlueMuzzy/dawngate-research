// Levels 10 and 20 give no ability rank (STATE.md): 10 ranks at level 11, 17 at 18, all 18 at 19.
const fs=require("fs");
// ---- 1. full combo on one target, everything landing, before Armor. [ranks],ratio ; hp% uses target 
const K={
 Kel:{Q:[[100,140,180,220,260],.6],W:[[60,95,130,165,200],.6],E:[[60,100,140,180,220],.4],R:[[175,275,375],.7]},
 Raina:{Q:[[65,100,135,170,205],.5],E:[[50,85,120,155,190],.4],R:[[150,225,300],.7],amp:[1.05,1.075,1.1,1.125,1.15]},
 Flin:{Q:[[60,105,150,195,240],.5],W:[[55,90,125,160,195],.4],E:[[60,100,140,180,220],.6],R:[[130,200,270],.6]},
 Renzo:{Q:[[80,130,180,230,280],.7],E:[[50,85,120,155,190],.5],R:[[175,275,375],.65]},
 Desecrator_noR:{Q:[[90,140,190,240,290],.8],E:[[75,115,155,195,235],.7]},
 Cerulean:{Q:[[81,135,189,243,297],.74],E:[[70,115,160,205,250],.6],R:[[240,360,480],.8]},
 Petrus_noHpPct:{Q:[[75,100,125,150,175],.6],W:[[55,80,105,130,155],.45],E:[[240,330,420,510,600],1.8],R:[[200,375,550],.9]},
};
const cfg=[["L6 (0 Power)",{hi:3,mid:1,lo:1,r:1},0],["L11 (20 Power)",{hi:5,mid:2,lo:1,r:2},20],["L18 (40 Power)",{hi:5,mid:5,lo:4,r:3},40],["L18 dmg build (200)",{hi:5,mid:5,lo:4,r:3},200]];
const Q=[40,60,80,100,120],Qr=.25,E=[55,90,125,160,195],Er=.4,R=[150,250,350],Rr=.7,st=[2,3,3,4,5];
for(const [n,rk,p] of cfg){const o={};
 for(const [k,v] of Object.entries(K)){let t=0;const sl=Object.keys(v).filter(x=>"QWE".includes(x));sl.forEach((s,i)=>{const r=[rk.hi,rk.mid,rk.lo][i];t+=v[s][0][r-1]+v[s][1]*p});if(v.R)t+=v.R[0][rk.r-1]+v.R[1]*p;if(v.amp)t*=v.amp[0];o[k]=Math.round(t)}
 const N=st[rk.hi-1],e=E[rk.mid-1]+Er*p,q=Q[rk.hi-1]+Qr*p;
 const bl=m=>e*(1+.5*(m-1));
 o["MUZ one pillar Q+E"]=Math.round(q+e);o["MUZ 2Q+2E"]=Math.round(2*q+bl(2));
 o["MUZ all standing, no R ("+N+")"]=Math.round(bl(N));o["MUZ R+all"]=Math.round(R[rk.r-1]+Rr*p+bl(N));o["MUZ R+all+2 stored Q"]=Math.round(R[rk.r-1]+Rr*p+bl(N)+2*q);
 console.log(n,o)}
// sustained per second at rank 5, no haste, 40 power
console.log("sustained r5: Kel",((284/8)+(224/7)+(236/9)).toFixed(0),"Raina",(225/5+206/8).toFixed(0),"Flin",(260/7+211/7+244/7).toFixed(0),"MUZ",((130+211)/8).toFixed(0));
// ---- 2. thresholds over items
const it=Object.values(JSON.parse(fs.readFileSync("data/items.json")));const by=Object.fromEntries(it.map(x=>[x.name,x]));
const S=x=>{const s=x.stats;return{hp:s.Health||0,haste:s.Haste||0,pow:s.Power||0,res:(s.Armor||0)+(s["Magic Resistance"]||0)}};
for(const T of [{hp:400,haste:35,pow:35,res:60},{hp:500,haste:45,pow:50,res:80},{hp:600,haste:50,pow:60,res:100}]){
 console.log("\nT",JSON.stringify(T));
 const lit=l=>{const a={hp:0,haste:0,pow:0,res:0};for(const n of l){const s=S(by[n]);for(const k in a)a[k]+=s[k]}return Object.keys(T).filter(k=>a[k]>=T[k])};
 for(const tier of ["advanced","legendary"]){const c={hp:0,haste:0,pow:0,res:0};let two=0,tot=0;for(const x of it.filter(x=>x.tier==tier)){tot++;const l=lit([x.name]);l.forEach(k=>c[k]++);if(l.length>1)two++}console.log(tier,tot,"lit alone:",JSON.stringify(c),"two+:",two)}
 const ps=JSON.parse(fs.readFileSync("tools/live_coach/playstyles.json"));globalThis.ps=ps;
 const B={ccDes:["Defiance","Rebirth","Order","Creation","Hope","Equilibrium"],ccPet:["Defiance","Hope","Rebirth","Equilibrium","Order","Creation"],armorBr:["Decay","Judgement","Ambition","Adamance","Subjugation","Defiance"],scal:["Strife","Judgement","Decay","Subjugation","Rampancy","Faith"],
  supTank:["Glory","Influence","Hope","Equilibrium","Harmony","Empathy"],all4:["Glory","Subjugation","Justice","Adamance","Pestilence","Influence"],pow:["Supremacy","Wisdom","Conquest","Judgement","Destruction","Rage"]};
 for(const [n,b] of Object.entries(B))console.log(n.padEnd(8),b.map((_,i)=>i+1+":"+lit(b.slice(0,i+1)).join("+")).join("  "));
}
// ---- 3. auras by level
for(const L of [6,10,14,18]){const rg=5+.75*L,pw=2+.25*L,th=3+.4*L;console.log("L"+L,"per pillar regen/5s",rg,"power/on-hit",pw,"thorns",th.toFixed(1),"| 3 pillars:",rg*3,pw*3,(th*3).toFixed(0),"| 5 with W:",rg*10,pw*10,(th*10).toFixed(0),"hp/s",(rg*2).toFixed(0))}
for(const n of [2,3,4,5])console.log(n,"pillars on r300 ring: chord",(600*Math.sin(Math.PI/n)).toFixed(0),"(slam reach 2x200=400)");

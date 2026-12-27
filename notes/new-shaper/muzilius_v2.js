// Muzilius version 2 (2026-12-26): whole-stock burst, steady damage, and R + W as an aura play. Paper math.
// Run: node notes/new-shaper/muzilius_v2.js   (tank numbers: muzilius_calc.js, same levels and Power)
const V={
 v1:{Q:[40,60,80,100,120],q:.25,E:[55,90,125,160,195],e:.4,held:[2,2,2,2,2],refill:[12,11,10,9,8],aura:{as:.05,pw:[2,.25],rg:[5,.75],heal:6,shred:3,th:[3,.4]}},
 v2:{Q:[30,45,60,75,90],q:.15,E:[45,70,90,115,140],e:.3,held:[2,2,3,3,4],refill:[10,9,8,7,6],aura:{as:.04,pw:[1.5,.2],rg:[4,.5],heal:5,shred:2.5,th:[2,.3]}}};
const stand=[2,3,3,4,5],R=[150,250,350],rr=.7;
const L=[["L6",3,1,1,0],["L11",5,2,2,20],["L18",5,5,3,40],["L18, 200 Power",5,5,3,200]]; // name, Q, E, R rank, Power
const blasts=(e,n)=>e*(1+.5*(n-1));
for(const [k,v] of Object.entries(V)){
 for(const [n,q,e,r,p] of L){const E=v.E[e-1]+v.e*p,Q=v.Q[q-1]+v.q*p,U=R[r-1]+rr*p,s=stand[q-1],h=v.held[q-1];
  console.log(k,n,"no R:",Math.round(blasts(E,s)),"| R + standing:",Math.round(U+blasts(E,s)),"| whole stock ("+(s+h)+" pillars):",Math.round(U+blasts(E,s+h)+h*Q));}
 console.log(k,"steady/s, rank 5, 40 Power:",((v.Q[4]+v.q*40+v.E[4]+v.e*40)/v.refill[4]).toFixed(0));
 const a=v.aura,at=(x)=>x[0]+x[1]*18;
 for(const [nm,u] of [["3 pillars",3],["5",5],["5 + W",10]]){
  // plain level 18 ranged carry, 200 Power, no Haste, before Armor
  const ad=58+2.2*17+200,base=1/1.4,sp=base*(1+.024*17),dps=ad*sp,pw=at(a.pw)*u;
  const up=(sp+base*a.as*u),dn=Math.max(sp-base*a.as*u,0);
  const pc=x=>Math.round((x/dps-1)*100)+"%";
  console.log(k,nm,"regen/5s",at(a.rg)*u,"= hp/s",(at(a.rg)*u/5).toFixed(0),"AS",Math.round(a.as*u*100)+"%","power",pw.toFixed(0),"thorns",(at(a.th)*u).toFixed(0),"heal cut",a.heal*u,"shred",a.shred*u,
   "| ally carry, attack speed only",pc(up*ad),"both",pc(up*(ad+pw)),"| enemy carry, AS only",pc(dn*ad),"both",pc(dn*(ad-pw)));}
}

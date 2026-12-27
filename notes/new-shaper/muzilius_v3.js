// Muzilius version 3 (2026-12-26): burst, steady damage and auras. Paper math, before Armor.
// Run: node notes/new-shaper/muzilius_v3.js   (tank numbers: muzilius_calc.js, same levels and Power)
const Q=[30,45,60,75,90],q=.15,E=[40,60,80,100,120],e=.25,R=[150,250,350],r=.7,held=[2,2,3,3,4],stand=[2,3,3,4,5],refill=[10,9,8,7,6];
const up=[8,11,14,17,20],down=[7,9,11,13,15],heal=[2,3,4,5,6],hp=.025,ult=1.3,cap=60; // per pillar, they add up; enemies at most -60%
const L=[["L6",3,1,1,0],["L11",5,2,2,20],["L18",5,5,3,40],["L18, 200 Power",5,5,3,200]]; // name, Q, E, R rank, Power
const blasts=(d,n)=>d*(1+.5*(n-1)); // the same target again within 3 s takes half
for(const [n,a,b,c,p] of L){const D=E[b-1]+e*p,U=R[c-1]+r*p,s=stand[a-1],h=held[a-1];
 console.log(n,"no R:",Math.round(blasts(D,s)),"| R + standing:",Math.round(U+blasts(D,s)),"| whole stock ("+(s+h)+" pillars):",Math.round(U+blasts(D,s+h)+h*(Q[a-1]+q*p)));}
console.log("steady/s, rank 5, 40 Power:",((Q[4]+q*40+E[4]+e*40)/refill[4]).toFixed(0));
// plain level 18 ranged carry, no Haste: attack speed only, so damage moves as much as attacks a second
const base=1/1.4,sp=base*(1+.024*17),pc=x=>Math.round(x*100)+"%";
for(const [nm,m] of [1,2,3,5].flatMap(n=>[[n+" of the same",n],[n+" during R",n*ult]]))
 console.log(nm,"| ally carry",pc(base*up[4]/100*m/sp),"| enemy carry",pc(-base*Math.min(cap,down[4]*m)/100/sp));
for(const w of [1,3,5])for(const p of [0,40])console.log("heal W rank",w,p,"Power:",heal[w-1]+hp*p,"a second per pillar,",Math.round((heal[w-1]+hp*p)*30),"over a pillar's 30 s");

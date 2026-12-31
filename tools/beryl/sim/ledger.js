// paper ledger at rank 5 / 1: per 10 s burst from ready, and per minute; Power and Haste of a support page. One target / one ally each unless said.
const L=[ // name, P, H, [damage, ratio, cd, hits, hardCC s, heal/shield, ratioHeal]
['Desecrator',50,40,[[290,.8,11,.75,0,0],[0,0,10,0,0,0],[235,.7,12,1,0,0]],'silence 0.75 every 5 s, AS+MS -35% 2 s'],
['Renzo',40,40,[[280,.7,4,0,0,0],[0,0,7,0,475,.95],[190,.5,9,1.25,0,0]],'heals one ally'],
['Raina',40,40,[[205,.5,5,.4,0,0],[190,.4,8,0,0,0]],'+15% damage on target'],
['Kel',40,40,[[260,.6,8,0,0,0],[200,.6,7,0,0,0],[220,.4,9,.5,0,0]],'slow 70%'],
['Dibs',90,40,[[380,1.1,4,0,0,0],[0,0,10,0,285,1.05],[275,.6,9,0,0,0]],'one ally'],
['Zeri',90,40,[[245,.55,7,0,0,0],[235,.6,10,1.2,0,0]],'silence counted; 25% of stats to ally'],
['Viyana',40,40,[[230,.6,8,0,200,0],[195,.5,14,0,370,0]],'']]
for(const [n,P,H,A,x] of L){const f=t=>{let d=0,c=0,h=0;for(const [D,r,cd,cc,s,sr] of A){const k=cd/(1+.5*H/100),m=1+Math.floor(t/k);d+=m*(D+r*P);c+=m*cc;h+=m*(s+sr*P)}return [d/t,c,h/t].map(v=>+v.toFixed(1))};console.log(n.padEnd(11),'10 s:',f(10).join(' / '),'  60 s:',f(60).join(' / '),x)}
for(const H of [0,40,110]){const P=60,ref=6/(1+.5*H/100);for(const [s,lab] of [[10,'10 s, 5 standing + 5 held'],[60,'60 s']]){const gap=1.5/(1+.5*H/100);const placed=s==10?Math.min(5+Math.floor(s/ref),Math.floor(s/gap)):5+Math.floor(s/ref),b=placed+5;console.log('Beryl H'+H,lab,'dmg/s',((placed*(90+.15*P)+b*(110+.2*P))/s).toFixed(0),'stun s possible',(b*.75).toFixed(1),'pillars steady',(15/ref).toFixed(1))}}
const h=16+.05*60;console.log('heal: own aura alone',h.toFixed(1),'a second to each in 9 m; own + 1 / 2.5 / 4 pillars, each ally:',[1,2.5,4].map(n=>(h*(1+n)).toFixed(0)).join(' / '));
for(const [r,q] of [[1,2],[1,30],[5,9]])0;

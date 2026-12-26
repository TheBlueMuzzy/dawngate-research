import fs from "node:fs"; import path from "node:path"; import {pathToFileURL} from "node:url";
const R=path.join(import.meta.dirname,"../..");
const b=await import(pathToFileURL(R+"/tools/live_coach/build.mjs")), sc=await import(pathToFileURL(R+"/tools/live_coach/score.mjs"));
const J=p=>JSON.parse(fs.readFileSync(p,"utf8")); const dir=process.argv[2]??R+"/results/live_feed/pages";
const seen=new Set();let M=fs.readdirSync(dir).map(f=>{try{return J(dir+"/"+f).match}catch{return null}}).filter(m=>m&&m.timeline&&m.seats.length===10&&m.seats.every(s=>!s.bot)&&(m.winner===1||m.winner===2)&&m.durationSec>=1200&&!seen.has(m.id)&&seen.add(m.id));
const clean=M.filter(m=>!m.seats.some(s=>s.left));
const med=a=>{a=[...a].sort((x,y)=>x-y);return a[Math.floor(a.length/2)]},mean=a=>a.reduce((p,q)=>p+q,0)/a.length;
const auc=(P)=>{const w=P.filter(p=>p[1]).map(p=>p[0]),l=P.filter(p=>!p[1]).map(p=>p[0]);let s=0;for(const x of w)for(const y of l)s+=x>y?1:x===y?.5:0;return s/(w.length*l.length)};
const boot=(rows,f)=>{const o=[];for(let i=0;i<300;i++){o.push(f(rows.map(()=>rows[Math.floor(Math.random()*rows.length)])))}o.sort((a,b)=>a-b);return [o[7],o[292]].map(x=>x.toFixed(2)).join("-")};
console.log("matches",M.length,"nobody left",clean.length,"dates",new Date(Math.min(...M.map(m=>m.started))*(M[0].started<1e12?1000:1)).toISOString().slice(0,10),new Date(Math.max(...M.map(m=>m.started))*(M[0].started<1e12?1000:1)).toISOString().slice(0,10));
console.log("distinct people",new Set(M.flatMap(m=>m.seats.map(s=>s.name))).size);
M=clean; const dur=M.map(m=>m.durationSec/60); console.log("length median",med(dur).toFixed(1),"share still going at 25/30/35",[25,30,35].map(x=>(dur.filter(d=>d>=x).length/dur.length).toFixed(2)).join(" "));
const jg=M.flatMap(m=>m.seats.filter(s=>s.roleName==="Hunter").map(s=>({m,s})));
console.log("hunters",jg.length,"teams with exactly 1",M.flatMap(m=>[1,2].map(t=>m.seats.filter(s=>s.team===t&&s.roleName==="Hunter").length)).reduce((o,n)=>(o[n]=(o[n]||0)+1,o),{}));
const TL=(m,seat)=>m.timeline.seats.find(x=>(x.seat??x.index)===seat);
for(const min of [5,10,15,20,25,30]){const i=m=>m.timeline.sec.findIndex(x=>x>=min*60);const g=[],l=[];for(const {m,s} of jg){const k=i(m),t=TL(m,s.seat);if(k<0||!t)continue;g.push(t.gold[k]);l.push(t.level[k])}console.log(`${min}:00 hunter n${g.length} vim median ${med(g)} level ${med(l)}`)}
// legendaries over time
const nl=[[],[],[],[],[],[]];const fin=[],pot=[];for(const {m,s} of jg){const L=s.purchases.filter(p=>p.kind==="buy"&&b.isFinal(p.name)).sort((x,y)=>x.ms-y.ms);L.slice(0,6).forEach((p,k)=>nl[k].push(p.ms/60000));fin.push(L.length)}
console.log("nth legendary: share who get it, median minute",nl.map(a=>`${(a.length/jg.length*100).toFixed(0)}% @${a.length?med(a).toFixed(1):"-"}`).join(" | "),"median count at end",med(fin));
// kills
let K=0,A=0;for(const m of M)for(const s of m.seats){K+=s.kills;A+=s.assists}console.log("kills/match",(K/M.length).toFixed(1),"assists per kill",(A/K).toFixed(2));
let hk=0,ha=0,tk=0;for(const {m,s} of jg){hk+=s.kills;ha+=s.assists;tk+=m.seats.filter(x=>x.team===s.team).reduce((p,x)=>p+x.kills,0)}console.log("hunter kills",(hk/jg.length).toFixed(1),"assists",(ha/jg.length).toFixed(1),"kill participation",((hk+ha)/tk).toFixed(2));
// kills clustering
let solo=0,tot=0,clus=0;for(const m of M){const k=m.timeline.events.filter(e=>e.kind==="kill").sort((x,y)=>x.ms-y.ms);for(const e of k){tot++;const n=k.filter(x=>Math.abs(x.ms-e.ms)<=15000).length;if(n>=3)clus++;if(n===1)solo++}}console.log("kills with 2+ others within 15 s",(clus/tot).toFixed(2),"alone",(solo/tot).toFixed(2));
// income split
const keys=["goldPassive","goldFromMinion","goldFromPlayerKill","goldFromAssist","goldFromObjective","goldFromTower","goldFromWellPassive","goldFromWellBounty","goldFromWorkers","goldRole"];
const GT=mean(jg.map(({s})=>s.stats.goldTotal||s.stats.gold));console.log("hunter Vim total",GT.toFixed(0),keys.map(k=>k.replace("goldFrom","").replace("gold","")+" "+(mean(jg.map(({s})=>s.stats[k]||0))/GT*100).toFixed(0)+"%").join(", "));
const h=(k)=>mean(jg.map(({s})=>s.stats[k]||0));console.log("cc caused s",(h("ccCausedMs")/1000).toFixed(0),"slow",(h("ccCausedSlowMs")/1000).toFixed(0),"cc endured s",(h("ccEnduredMs")/1000).toFixed(0),"stun",(h("ccEnduredStunMs")/1000).toFixed(0),"dead s",(h("timeDeadMs")/1000).toFixed(0),"dmg from shapers",h("damageTakenFromShapers").toFixed(0),"dmg to shapers",h("damageToShapers").toFixed(0),"heal self",h("healingSelf").toFixed(0));
// damage type estimate vs shapers: taken physical minus npc
const ps=[];for(const {s} of jg){const x=s.stats,ph=x.damageTakenPhysical-x.damageTakenFromNpcs,a=ph+x.damageTakenMagical;if(a>0)ps.push(ph/a)}console.log("hunter damage from shapers physical share (npc=physical) mean",mean(ps).toFixed(2));
// enemy defences vs sim's average enemy
const items=b.items,F=[...items.values()].filter(i=>b.isFinal(i.name));const per=st=>mean(F.map(i=>(i.stats?.[st]??0)/i.cost_total));
for(const min of [15,20,25]){const ar=[],mr=[],hp=[],pw=[],sp=[];for(const m of M){if(m.durationSec<min*60)continue;for(const s of m.seats){const bag=new b.Bag();for(const p of s.purchases.filter(p=>b.isItem(p.name)&&p.ms<=min*60000).sort((x,y)=>x.ms-y.ms))p.kind==="buy"?bag.buy(p.name):bag.drop(p.name);const S=k=>bag.held.reduce((q,n)=>q+(items.get(n).stats?.[k]??0),0);ar.push(S("Armor"));mr.push(S("Magic Resistance"));hp.push(S("Health"));pw.push(S("Power"));sp.push(bag.held.reduce((q,n)=>q+items.get(n).cost_total,0))}}
const q=(a,p)=>[...a].sort((x,y)=>x-y)[Math.floor(p*(a.length-1))];const v=mean(sp);console.log(`${min}:00 n${ar.length} spent ${v.toFixed(0)} real vs sim-average for that Vim: Armor ${mean(ar).toFixed(0)}/${(v*per("Armor")).toFixed(0)} (p10 ${q(ar,.1)} p90 ${q(ar,.9)}) MR ${mean(mr).toFixed(0)}/${(v*per("Magic Resistance")).toFixed(0)} (p90 ${q(mr,.9)}) Health ${mean(hp).toFixed(0)}/${(v*per("Health")).toFixed(0)} Power ${mean(pw).toFixed(0)}/${(v*per("Power")).toFixed(0)} (p90 ${q(pw,.9)})`)}
// kit coverage
const kits=new Set(Object.keys(J(R+"/results/coach_threat.json").profiles));let c=0,n=0,miss={};for(const m of M)for(const s of m.seats){n++;if(kits.has(s.shaper))c++;else miss[s.shaper]=(miss[s.shaper]||0)+1}console.log("enemy seats with a kit in the threat table",(c/n).toFixed(2),"most common missing",Object.entries(miss).sort((x,y)=>y[1]-x[1]).slice(0,14).map(x=>x.join(" ")).join(", "));
const hs={};for(const{s}of jg)hs[s.shaper]=(hs[s.shaper]||0)+1;console.log("hunter picks",Object.entries(hs).sort((x,y)=>y[1]-x[1]).slice(0,15).map(x=>x.join(" ")).join(", "));
// grades vs winning
for(const min of [10,15,20]){const out={};const rows=[];for(const{m,s}of jg){const l=b.lineOf(m,s);if(!l)continue;const k=m.timeline.sec.findIndex(x=>x>=min*60);if(k<0)continue;const t=m.timeline.sec[k],o=Object.fromEntries(b.GRADES.map((g,i)=>[g,sc.lead(g,l[k][i],t)]));o.total=mean(b.GRADES.map(g=>sc.score(o[g])));const T=m.timeline.teams,me=T.find(x=>x.team===s.team),en=T.find(x=>x.team!==s.team);o.teamVim=me.gold[k]-en.gold[k];o.teamKills=me.kills[k]-en.kills[k];const ev=m.timeline.events.filter(e=>e.ms<=min*60000);const cnt=(kind,tm)=>ev.filter(e=>e.kind===kind&&(kind!=="structure"||e.b===9)&&e.a===tm).length;o.bindings=cnt("structure",s.team)-cnt("structure",3-s.team);o.wells=cnt("well",s.team)-cnt("well",3-s.team);rows.push([o,s.team===m.winner])}
console.log(`at ${min}:00 how well it tells winner from loser (0.5 = coin flip), n${rows.length}: `+Object.keys(rows[0][0]).map(g=>{const P=rows.map(r=>[r[0][g],r[1]]);return `${g} ${auc(P).toFixed(2)} (${boot(P,auc)})`}).join(", "))}
// final per-player stats vs winning: rates per minute
{const T=[];for(const m of M)for(const t of[1,2]){const S=m.seats.filter(s=>s.team===t),e=m.timeline.events;T.push([{firstBinding:0,wellsTaken:e.filter(x=>x.kind==="well"&&x.a===t).length},t===m.winner,m])}
let fb=[0,0],fk=[0,0];for(const m of M){const e=m.timeline.events,x=e.filter(x=>x.kind==="structure"&&x.b===9).sort((p,q)=>p.ms-q.ms)[0];if(x){fb[1]++;if(x.a===m.winner)fb[0]++}const y=e.filter(x=>x.kind==="kill").sort((p,q)=>p.ms-q.ms)[0];if(y){fk[1]++;if(m.seats.find(s=>s.seat===y.a)?.team===m.winner)fk[0]++}}console.log("first binding wins",fb.join("/"),"first kill wins",fk.join("/"));
// after a binding: were there kills in the 60 s before by the same team
let bd=0,kb=0;for(const m of M){const e=m.timeline.events;for(const x of e.filter(x=>x.kind==="structure"&&x.b===9)){bd++;if(e.some(k=>k.kind==="kill"&&k.ms<=x.ms&&x.ms-k.ms<=45000&&m.seats.find(s=>s.seat===k.a)?.team===x.a))kb++}}console.log("bindings with a kill by that team in the 45 s before",kb+"/"+bd);
let kk=0,conv=0;for(const m of M){const e=m.timeline.events;for(const k of e.filter(x=>x.kind==="kill")){const t=m.seats.find(s=>s.seat===k.a)?.team;if(!t)continue;kk++;if(e.some(x=>x.ms>=k.ms&&x.ms-k.ms<=45000&&((x.kind==="structure"&&x.b===9)||x.kind==="well"||x.kind==="guardian")&&x.a===t))conv++}}console.log("kills followed by a binding/well/guardian for that team in 45 s",(conv/kk).toFixed(2))}
// hunter item popularity
const pop={},six=["Basko","Petrus","Salous","Freia","Desecrator","Viridian"];for(const{s}of jg){for(const x of new Set(s.purchases.filter(p=>p.kind==="buy"&&b.isFinal(p.name)).map(p=>p.name))){(pop[x]??=[0,0]);pop[x][0]++;if(s.won)pop[x][1]++}}console.log("hunter legendaries",Object.entries(pop).sort((x,y)=>y[1][0]-x[1][0]).slice(0,22).map(([k,v])=>`${k} ${v[0]}`).join(", "));
for(const S of six){const p={},x=jg.filter(q=>q.s.shaper===S);for(const{s}of x)for(const y of new Set(s.purchases.filter(p=>p.kind==="buy"&&b.isFinal(p.name)).map(p=>p.name)))p[y]=(p[y]||0)+1;console.log(S,x.length,Object.entries(p).sort((a,b)=>b[1]-a[1]).slice(0,8).map(a=>a.join(" ")).join(", "))}

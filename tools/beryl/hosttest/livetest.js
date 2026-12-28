// makes hostrun/livetest.lua: a Q, then edited scripts pushed mid-match by live.js, a Q, then a broken push, a Q
const fs=require('fs'),path=require('path'),cp=require('child_process'),run=path.join(__dirname,'hostrun'),src=path.join(__dirname,'../mod/beryl/scripts');
fs.mkdirSync(run,{recursive:true});
const push=(name,edits,only)=>{const d=path.join(run,name);fs.mkdirSync(d,{recursive:true});for(const f of fs.readdirSync(d))fs.unlinkSync(path.join(d,f));  // no scripts of an older name
 for(const f of fs.readdirSync(src))if(!only||f===only)fs.writeFileSync(path.join(d,f),fs.readFileSync(path.join(src,f),'utf8'));
 for(const[f,a,b]of edits){const p=path.join(d,f+'.lua'),s=fs.readFileSync(p,'utf8');if(s.split(a).length!==2)throw Error(name+': '+a);fs.writeFileSync(p,s.replace(a,()=>b))}
 cp.execFileSync(process.execPath,[path.join(__dirname,'../live.js'),d,path.join(run,name+'.lua')]);return '(function()\n'+fs.readFileSync(path.join(run,name+'.lua'),'utf8').split('\n').map(l=>l.replace(/\s+-- [^"']*$/,'').trim()).filter(l=>l&&!l.startsWith('--')).join('\n')+'\nend)'};
const Q='ability_Beryl_Q_Pillar';
const good=push('push_good',[[Q,'Q.auraRadius = 10 ','Q.auraRadius = 8 '],[Q,'Q.ringStrength = 100 ','Q.ringStrength = 50 '],['ability_Beryl_W_Aura','W.order = { "speed", "heal", "attack" }','W.order = { "attack", "heal", "speed" }'],[Q,'Q.fallTime = 0.25','Q.fallTime = 1.5'],['modifier_Beryl_Passive','M.Step = function( p, t )','M.Step = function( p, t )\n  beryl_steps = ( beryl_steps or 0 ) + 1']]);
const bad=push('push_bad',[[Q,'Q.auraRadius = 10 ','Q.auraRadius = nothing.here ']],Q+'.lua');
const f=fs.readFileSync(path.join(__dirname,'fall.lua'),'utf8').replace(/\r\n/g,'\n'),i=f.indexOf('S[1]=function()'),j=f.indexOf('if now>=T.at');
fs.writeFileSync(path.join(run,'livetest.lua'),f.slice(0,i)+`local good,bad=${good},${bad}
S[1]=function()
  local names={} for _,r in ipairs{7,8,10} do for _,n in ipairs{'warning_'..r..'m','break_'..r..'m'} do names[tostring(nUtil.GetAsset('beryl_'..n..'.ServerEventDef'))]=n end
    for _,k in ipairs{'speed','heal','attack'} do local u='rune_'..k..'_'..r..'m' names[tostring(nUtil.GetAsset('beryl_'..u..'.ServerEventDef'))]=u for _,a in ipairs{50,75,100} do local n='ring_'..k..'_'..r..'m_'..a names[tostring(nUtil.GetAsset('beryl_'..n..'.ServerEventDef'))]=n end end end
  for _,n in ipairs{'glow_speed','glow_attack'} do names[tostring(nUtil.GetAsset('beryl_'..n..'.ServerEventDef'))]=n end
  local k=0 for _ in pairs(names) do k=k+1 end p('different effects %d (must be 44)',k)
  T.fx={} local c,d=nEffect.CreateEffect,nEffect.DestroyEffect
  nEffect.CreateEffect=function(stays,a,...) local e=c(stays,a,...) if stays and e then T.fx[tostring(e)]=names[tostring(a)] or 'other' end return e end
  nEffect.DestroyEffect=function(o,x,e) T.fx[tostring(e)]=nil return d(o,x,e) end
  T.tab=ability_Beryl_Q_Pillar T.req=require
  put(T.m,at(-9,0)) put(T.e,at(4.5,0)) cast(at(0,0)) return .7 end
S[2]=function() p('before, 0.7 s: pillars %d | %s',#beryl_pillars,fx()) return 1.3 end
S[3]=function() p('before, 2 s: pillars %d | %s',#beryl_pillars,fx())
  p('PUSH: %s',good()) p('again: [%s] (must be empty)',good()) p('same table %s, require back %s, standing pillars %d (must be 1)',tostring(T.tab==ability_Beryl_Q_Pillar),tostring(T.req==require),#beryl_pillars)
  put(T.e,at(0,18.5)) cast(at(0,14)) return 1.3 end
S[4]=function() p('after, 1.3 s: pillars %d (must be 1: the fall is 1.5 s now) | %s',#beryl_pillars,fx()) return 1.2 end
S[5]=function() p('after, 2.5 s: pillars %d | %s | running engine room uses the new code: %s steps',#beryl_pillars,fx(),tostring(beryl_steps))
  p('BAD PUSH: %s',bad()) p('require back %s',tostring(T.req==require)) cast(at(0,-14)) return 2.5 end
S[6]=function() p('after the bad push: pillars %d | %s',#beryl_pillars,fx()) p('ALLDONE') return 99 end
`+f.slice(j));
if(fs.statSync(path.join(run,'livetest.lua')).size>65000)throw Error('livetest.lua is too long: the test host reads 64 KB');

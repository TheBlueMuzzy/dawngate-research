-- the fall: one Q, printed about every probe: ring, height of the falling crystal, when the wall, the hit and the aura come; ends with ALLDONE
local out={}
local function p(f,...) out[#out+1]=select('#',...)>0 and string.format(f,...) or f end
T=T or {step=0,at=0,log={}}
local now=nGameSimulator.GetGameTime()
local function same(a,b) return tostring(a)==tostring(b) end
local function dist(a,b) return math.sqrt((a.x-b.x)^2+(a.y-b.y)^2) end
local Q=nUtil.SPID('ability_Beryl_Q_Pillar')
local function speed(id) return nAttribute.GetDerivedAttributeValue(id,nDerivedAttributeType.Movespeed) end
local function held() local m=nModifier.GetFirstModifierByGUID(T.m,nUtil.SPID('modifier_Beryl_Q_Held')) if m==nil or m==kObjIDNone then return 'none' end return nModifier.GetStackCount(m) end
local function put(id,pos) nLocomotion.TeleportToPositionAndFacing(id,pos,kForwardVector) end
local function at(dx,dy) local v=nVector.create(T.c.x+dx,T.c.y+dy,0) v.z=nLocomotion.GetTerrainHeightAtPosition and T.c.z or 0 return v end
local function cast(pos) local r,i=nAbility.RequestAbility(Q,T.m,kObjIDNone,pos,nAbility.GetAbilityRank(T.m,Q),0,nAbilitySlot.Q,kObjIDNone,true,false,nil) p('cast at %.1f,%.1f -> %s %s',pos.x-T.c.x,pos.y-T.c.y,tostring(r),tostring(i)) end
local function gap(pos) local f,n=nLocomotion.GetClosestPosition(T.e,pos) return f and dist(n,pos) or -1 end
local function state(w) p('%s: t %.1f held %s pillars %d | M %.1f m speed %.2f hp %.0f alive %s | E %.1f m speed %.2f hp %.0f',w,now-T.t0,tostring(held()),#beryl_pillars,dist(nGameObject.GetPosition(T.m),T.c),speed(T.m),nGameObject.GetHitPoints(T.m),tostring(nGameObject.IsAlive(T.m)),dist(nGameObject.GetPosition(T.e),T.c),speed(T.e),nGameObject.GetHitPoints(T.e)) end
local S={}
S[0]=function()
  local spot=nVector.create(-89,47,0)
  local function make(noun,team,x) return nObjectManager.CreateObject(nUtil.GetAsset(noun),team,nVector.create(spot.x+x,spot.y,0),kIdentityQuaternion,1) end
  T.m=make('beryl.Noun',1,-6) T.e=make('desecrator.Noun',2,1)
  p('made %s %s, hp %.0f / %.0f',tostring(T.m),tostring(T.e),nGameObject.GetHitPoints(T.m),nGameObject.GetHitPoints(T.e))
  local pg,ar=nPlayer.GetPlayerControlledObjectID,nAbility.GetAbilityRank
  nPlayer.GetPlayerControlledObjectID=function(i) if i==0 then return T.m elseif i==1 then return T.e end return pg(i) end
  nAbility.GetAbilityRank=function(o,g) if same(o,T.m) then return 5 end return ar(o,g) end
  local f,n=nLocomotion.GetClosestPosition(T.m,spot) T.c=f and n or spot T.t0=now p('arena %.1f %.1f %.1f',T.c.x,T.c.y,T.c.z)
  local r=nModifier.RequestModifier(T.m,T.m,nUtil.SPID('modifier_Beryl_Passive'),kObjIDNone,1,kZeroVector,nil) p('passive -> %s',tostring(r)) return 1 end
local function fx() local l={} for _,n in pairs(T.fx) do l[#l+1]=n end table.sort(l) return table.concat(l,' ') end
-- R: three standing pillars move to an even ring, hit each enemy once, bigger rings and stronger aura for a while
local X,R=nUtil.SPID("ability_Beryl_E_Explode"),nUtil.SPID("ability_Beryl_R_Slam")
local function req(a,slot,pos,rank) local r,w=nAbility.RequestAbility(a,T.m,kObjIDNone,pos,rank,0,slot,kObjIDNone,true,false,nil) if not r then p("refused: %s",tostring(w)) end end
local function spots() local l={} for _,x in ipairs(beryl_pillars) do l[#l+1]=string.format("(%.1f,%.1f) ring %d x%.1f",x.pos.x-T.c.x,x.pos.y-T.c.y,x.circle,x.strength) end return #l.." standing: "..table.concat(l," ") end
local W,Bs=nUtil.SPID("ability_Beryl_W_Aura"),nUtil.SPID("ability_Beryl_Basic")
local function hp(o) return nGameObject.GetHitPoints(o) end
local function names() local l={} for _,x in ipairs(beryl_pillars) do l[#l+1]=x.aura end return table.concat(l," ") end
if T.swing then local h=hp(T.e) if T.sh and h<T.sh-3 then T.hits[#T.hits+1]={now,T.sh-h} end T.sh=h
  if nAbility.GetCooldownRemaining(T.m,Bs)<=0 then nAbility.RequestAbility(Bs,T.m,T.e,nGameObject.GetPosition(T.e),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) end end
local function rate() local n=#T.hits if n<2 then return -1,0 end return (T.hits[n][1]-T.hits[1][1])/(n-1),T.hits[n][2] end
local function far() local l,a={},nGameObject.GetPosition(T.m) for _,x in ipairs(beryl_pillars) do l[#l+1]=string.format("%s %.1f m",x.aura,dist(a,x.pos)) end return table.concat(l,", ") end
local function up(o) nGameObject.HealDamage(kObjIDNone,o,5000,0,0,false,false,false,false) end
local function press() req(W,nAbilitySlot.W,nGameObject.GetPosition(T.m),5) end
-- W: the order, a pillar keeps its aura, Speed and Heal two sides
-- Heal: his Health per second in one Heal pillar, after the enemy hit him; with 100 Power
local Eb=nUtil.SPID("ability_Desecrator_Basic")
if T.hurt and nAbility.GetCooldownRemaining(T.e,Eb)<=0 then nAbility.RequestAbility(Eb,T.e,T.m,nGameObject.GetPosition(T.m),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) end
-- the auras she carries [M 2026-12-31]: only from her own pillars, 3 s after leaving, one of each kind, no Armor from them
local function at1(id,s) return nAttribute.GetAttributeValue(id,nAttributeType[s]) end
local function rings() local l={} for _,n in pairs(T.fx) do l[#l+1]=n end table.sort(l) return table.concat(l," ") end
local function ok(good,f,...) p((good and "ok   " or "WRONG ")..f,...) end
local function is(a,b) return math.abs(a-b)<.011 end
local function sp() return at1(T.m,"MovementSpeedPercentIncrease") end
local function atk() return at1(T.m,"AttackSpeedIncrease") end
local function regen() return at1(T.m,"HealthRegen")-T.r0 end
local function slow() return at1(T.e,"MovementSpeedPercentDecrease") end
local function armor() return at1(T.m,"PhysicalDamageReduction")-T.a0 end
S[1]=function() local names={} for _,k in ipairs{"speed","heal","attack"} do for r=1,3 do local n="carry_"..k.."_"..r names[tostring(nUtil.GetAsset("beryl_"..n..".ServerEventDef"))]=k..r end end
  T.fx={} local c,d=nEffect.CreateEffect,nEffect.DestroyEffect
  nEffect.CreateEffect=function(stays,x,...) local e=c(stays,x,...) if stays and e and names[tostring(x)] then T.fx[tostring(e)]=names[tostring(x)] end return e end
  nEffect.DestroyEffect=function(o,x,e) T.fx[tostring(e)]=nil return d(o,x,e) end
  put(T.m,at(0,0)) put(T.e,at(3,0)) beryl_auras.next=0 T.r0,T.a0=at1(T.m,"HealthRegen"),at1(T.m,"PhysicalDamageReduction") return 1 end
S[2]=function() ok(sp()==0 and slow()==0 and rings()=="","no pillar: nothing around her (speed %.2f, enemy slow %.2f, rings '%s')",sp(),slow(),rings()) put(T.e,at(0,20)) cast(at(4,-4)) return 1.7 end
S[3]=function() ok(is(sp(),.30),"in a Speed pillar: %.2f (0.15 pillar + 0.15 carried)",sp()) ok(rings()=="speed1","ring: %s",rings()) put(T.m,at(0,18)) T.t1=now return 2 end
S[4]=function() put(T.e,at(9.6,18)) return .5 end
S[5]=function() ok(is(sp(),.15),"%.1f s after leaving: %.2f (0.15 carried)",now-T.t1,sp()) ok(is(slow(),.20),"enemy %.1f m from her slowed %.2f (0.20: the reach is 10 m)",dist(nGameObject.GetPosition(T.e),nGameObject.GetPosition(T.m)),slow()) ok(math.abs(armor())<.1,"no Armor from the carried aura (%.1f)",armor()) return .9 end
S[6]=function() ok(sp()==0 and slow()==0 and rings()=="","%.1f s after leaving: gone (%.2f, %.2f, rings '%s')",now-T.t1,sp(),slow(),rings()) put(T.e,at(-14,18)) put(T.m,at(0,0)) press() return .3 end
S[7]=function() ok(regen()<1,"a press of W alone gives no aura (regen %.0f)",regen()) cast(at(-4,-4)) return 1.7 end
S[8]=function() press() return .3 end
S[9]=function() cast(at(0,3)) return 1.7 end
S[10]=function() ok(is(sp(),.30) and is(atk(),.40) and math.abs(regen()-230)<3,"in all three: speed %.2f (0.30), attack %.2f (0.40), regen +%.0f (230)",sp(),atk(),regen()) ok(rings()=="attack3 heal2 speed1","rings, oldest outside: %s",rings())
  ok(math.abs(armor())<.1,"she herself in three rings: no Armor (%.1f)",armor()) put(T.m,at(-4,10.5)) T.sub=0 return 1.5 end
S[11]=function() T.sub=T.sub+1 if T.sub<4 then T.step=10 end
  if T.sub==1 then ok(rings()=="attack3 heal2 speed1","1.5 s in the Attack pillar only: still %s",rings()) return 2 end
  if T.sub==2 then ok(rings()=="attack1","Speed and Heal fell off, Attack moved out: %s",rings()) put(T.m,at(0,0)) return .5 end
  if T.sub==3 then ok(rings()=="attack1 heal3 speed2","back in all three: %s",rings()) put(T.m,at(0,18)) T.t1=now return 2.4 end
  return .05 end
S[12]=function() ok(is(sp(),.15) and is(atk(),.20) and math.abs(regen()-115)<3,"%.1f s after leaving, all three carried: %.2f %.2f +%.0f (0.15 0.20 115)",now-T.t1,sp(),atk(),regen()) return 1 end
S[13]=function() ok(sp()==0 and atk()==0 and regen()<1 and rings()=="","%.1f s after: all gone (rings '%s')",now-T.t1,rings()) return 6 end
S[14]=function() cast(at(4,-4)) return 1.6 end
S[15]=function() cast(at(-4,-4)) return 1.6 end
S[16]=function() local n=0 for _,x in ipairs(beryl_pillars) do if x.aura=="attack" and dist(x.pos,at(0,0))<=10 then n=n+1 end end put(T.m,at(0,0)) T.k=n return .5 end
S[17]=function() ok(T.k>=2 and is(atk(),.2*T.k+.2),"in %d Attack pillars: %.2f (%.2f: carried counts once)",T.k,atk(),.2*T.k+.2) p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

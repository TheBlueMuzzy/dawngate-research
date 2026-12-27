-- the fall: one Q, printed about every probe: ring, height of the falling crystal, when the wall, the hit and the aura come; ends with ALLDONE
local out={}
local function p(f,...) out[#out+1]=select('#',...)>0 and string.format(f,...) or f end
T=T or {step=0,at=0,log={}}
local now=nGameSimulator.GetGameTime()
local function same(a,b) return tostring(a)==tostring(b) end
local function dist(a,b) return math.sqrt((a.x-b.x)^2+(a.y-b.y)^2) end
local Q=nUtil.SPID('ability_Muzilius_Q_Pillar')
local function speed(id) return nAttribute.GetDerivedAttributeValue(id,nDerivedAttributeType.Movespeed) end
local function held() local m=nModifier.GetFirstModifierByGUID(T.m,nUtil.SPID('modifier_Muzilius_Q_Held')) if m==nil or m==kObjIDNone then return 'none' end return nModifier.GetStackCount(m) end
local function put(id,pos) nLocomotion.TeleportToPositionAndFacing(id,pos,kForwardVector) end
local function at(dx,dy) local v=nVector.create(T.c.x+dx,T.c.y+dy,0) v.z=nLocomotion.GetTerrainHeightAtPosition and T.c.z or 0 return v end
local function cast(pos) local r,i=nAbility.RequestAbility(Q,T.m,kObjIDNone,pos,nAbility.GetAbilityRank(T.m,Q),0,nAbilitySlot.Q,kObjIDNone,true,false,nil) p('cast at %.1f,%.1f -> %s %s',pos.x-T.c.x,pos.y-T.c.y,tostring(r),tostring(i)) end
local function gap(pos) local f,n=nLocomotion.GetClosestPosition(T.e,pos) return f and dist(n,pos) or -1 end
local function state(w) p('%s: t %.1f held %s pillars %d | M %.1f m speed %.2f hp %.0f alive %s | E %.1f m speed %.2f hp %.0f',w,now-T.t0,tostring(held()),#muzilius_pillars,dist(nGameObject.GetPosition(T.m),T.c),speed(T.m),nGameObject.GetHitPoints(T.m),tostring(nGameObject.IsAlive(T.m)),dist(nGameObject.GetPosition(T.e),T.c),speed(T.e),nGameObject.GetHitPoints(T.e)) end
local S={}
S[0]=function()
  local spot=nVector.create(-89,47,0)
  local function make(noun,team,x) return nObjectManager.CreateObject(nUtil.GetAsset(noun),team,nVector.create(spot.x+x,spot.y,0),kIdentityQuaternion,1) end
  T.m=make('muzilius.Noun',1,-6) T.e=make('desecrator.Noun',2,1)
  p('made %s %s, hp %.0f / %.0f',tostring(T.m),tostring(T.e),nGameObject.GetHitPoints(T.m),nGameObject.GetHitPoints(T.e))
  local pg,ar=nPlayer.GetPlayerControlledObjectID,nAbility.GetAbilityRank
  nPlayer.GetPlayerControlledObjectID=function(i) if i==0 then return T.m elseif i==1 then return T.e end return pg(i) end
  nAbility.GetAbilityRank=function(o,g) if same(o,T.m) then return 5 end return ar(o,g) end
  local f,n=nLocomotion.GetClosestPosition(T.m,spot) T.c=f and n or spot T.t0=now p('arena %.1f %.1f %.1f',T.c.x,T.c.y,T.c.z)
  local r=nModifier.RequestModifier(T.m,T.m,nUtil.SPID('modifier_Muzilius_Passive'),kObjIDNone,1,kZeroVector,nil) p('passive -> %s',tostring(r)) return 1 end
local function fx() local l={} for _,n in pairs(T.fx) do l[#l+1]=n end table.sort(l) return table.concat(l,' ') end
-- R: three standing pillars move to an even ring, hit each enemy once, bigger rings and stronger aura for a while
local X,R=nUtil.SPID("ability_Muzilius_E_Explode"),nUtil.SPID("ability_Muzilius_R_Slam")
local function req(a,slot,pos,rank) local r,w=nAbility.RequestAbility(a,T.m,kObjIDNone,pos,rank,0,slot,kObjIDNone,true,false,nil) if not r then p("refused: %s",tostring(w)) end end
local function spots() local l={} for _,x in ipairs(muzilius_pillars) do l[#l+1]=string.format("(%.1f,%.1f) ring %d x%.1f",x.pos.x-T.c.x,x.pos.y-T.c.y,x.circle,x.strength) end return #l.." standing: "..table.concat(l," ") end
local W,Bs=nUtil.SPID("ability_Muzilius_W_Aura"),nUtil.SPID("ability_Muzilius_Basic")
local function hp(o) return nGameObject.GetHitPoints(o) end
local function names() local l={} for _,x in ipairs(muzilius_pillars) do l[#l+1]=x.aura end return table.concat(l," ") end
if T.swing then local h=hp(T.e) if T.sh and h<T.sh-3 then T.hits[#T.hits+1]={now,T.sh-h} end T.sh=h
  if nAbility.GetCooldownRemaining(T.m,Bs)<=0 then nAbility.RequestAbility(Bs,T.m,T.e,nGameObject.GetPosition(T.e),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) end end
local function rate() local n=#T.hits if n<2 then return -1,0 end return (T.hits[n][1]-T.hits[1][1])/(n-1),T.hits[n][2] end
local function far() local l,a={},nGameObject.GetPosition(T.m) for _,x in ipairs(muzilius_pillars) do l[#l+1]=string.format("%s %.1f m",x.aura,dist(a,x.pos)) end return table.concat(l,", ") end
local function up(o) nGameObject.HealDamage(kObjIDNone,o,5000,0,0,false,false,false,false) end
local function press() req(W,nAbilitySlot.W,nGameObject.GetPosition(T.m),5) end
-- W: the order, a pillar keeps its aura, Speed and Heal two sides
-- the passive: 3 Armor and Magic Resistance (level 1) per other shaper per ring, friend or enemy; and R makes every aura stronger
local function res(o) return nAttribute.GetAttributeValue(o,nAttributeType.PhysicalDamageReduction),nAttribute.GetAttributeValue(o,nAttributeType.MagicalDamageReduction) end
local function say(w,n) local x,y=res(T.m) p("%s: Armor +%.2f, Magic Resistance +%.2f (must be %d x %.2f)",w,x-T.ar,y-T.mr,n,modifier_Muzilius_Passive.Resist(T.m)) end
S[1]=function() put(T.m,at(-9,-9)) put(T.e,at(0,18)) T.f=nObjectManager.CreateObject(nUtil.GetAsset("raider.Noun"),1,at(0,18),kIdentityQuaternion,1)
  local g=nPlayer.GetPlayerControlledObjectID nPlayer.GetPlayerControlledObjectID=function(i) if i==2 then return T.f end return g(i) end T.ar,T.mr=res(T.m) cast(at(-4,0)) return 1.7 end
S[2]=function() cast(at(4,0)) return 1.7 end
S[3]=function() put(T.m,at(0,-1)) return .4 end
S[4]=function() say("only himself",0) put(T.e,at(0,1.5)) return .4 end
S[5]=function() say("one enemy in two rings",2) put(T.f,at(8,0)) return .4 end
S[6]=function() up(T.e) say("and an ally in one",3) req(X,nAbilitySlot.E,at(-4,0),5) return 1 end
S[7]=function() say("one pillar shattered 1 s ago",3) req(X,nAbilitySlot.E,at(4,0),5) return .8 end
S[8]=function() up(T.e) say("1.8 s after the first, 0.8 s after the second",3) return .7 end
S[9]=function() say("2.5 s after the first, 1.5 s after the second",2) return .8 end
S[10]=function() up(T.e) say("2.3 s after the second",0) put(T.f,at(0,18)) cast(at(0,0)) return 1.7 end
S[11]=function() say("one enemy, one ring",1) req(R,nAbilitySlot.R,nGameObject.GetPosition(T.e),3) return 1.2 end
S[12]=function() local l={} for k in pairs(muzilius_touched[tostring(T.m)]) do l[#l+1]=k end local x=muzilius_pillars[1].pos p("counts (pillar/player): %s; ally %.1f m, enemy %.1f m from it",table.concat(l,", "),dist(nGameObject.GetPosition(T.f),x),dist(nGameObject.GetPosition(T.e),x)) say("the same pillar moved by R, enemy and maybe the ally (14 m)",#l) for _,x in ipairs(muzilius_pillars) do p("during R: ring %d, aura x%.1f (must be 14 and 1.3)",x.circle,x.strength) end p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

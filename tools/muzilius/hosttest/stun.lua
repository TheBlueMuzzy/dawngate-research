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
-- Shatter: a stutter stun on a shaper (timed), damage but no stun on a minion, two in a row
local stunId=nUtil.SPID("modifier_Raider_E_Stun")
local function on(id) local m=nModifier.GetFirstModifierByGUID(id,stunId) return m~=nil and m~=kObjIDNone end
local function boom(pos) nAbility.RequestAbility(nUtil.SPID("ability_Muzilius_E_Explode"),T.m,kObjIDNone,pos,5,0,nAbilitySlot.E,kObjIDNone,true,false,nil) end
if T.watch then
  local e=on(T.e) if e and not T.s0 then T.s0=now T.p0=nGameObject.GetPosition(T.e) end
  if T.s0 and not e then p("%s: shaper stunned %.2f s, moved %.2f m meanwhile",T.watch,now-T.s0,dist(nGameObject.GetPosition(T.e),T.p0)) T.s0=nil end
  if T.n and on(T.n) then T.bad=true end
end
S[1]=function() put(T.m,at(-9,-9)) put(T.e,at(0,18)) cast(at(0,0)) return 1.7 end
S[2]=function() cast(at(9,0)) return 1.7 end
S[3]=function() T.n=nObjectManager.CreateObject(nUtil.GetAsset("Minion_Mortal_Melee.Noun"),2,at(4,-4),kIdentityQuaternion,1) put(T.e,at(4.5,4)) return .3 end
S[4]=function() T.watch="one Shatter" T.h=nGameObject.GetHitPoints(T.n) nLocomotion.MoveToPointExact(T.e,at(4.5,14)) boom(at(0,0)) return .15 end
S[5]=function() p("minion lost %.0f (must be over 0)",T.h-nGameObject.GetHitPoints(T.n)) return 1 end
S[6]=function() p("walks again: now %.1f m from where he was stunned",dist(nGameObject.GetPosition(T.e),T.p0)) p("minion stunned: %s (must be nil)",tostring(T.bad)) T.n=nil put(T.e,at(4.5,4)) cast(at(0,0)) return 1.7 end
S[7]=function() put(T.m,at(0,-9)) put(T.e,at(4.5,3)) T.watch="two, 0.2 s apart" boom(at(0,0)) return .2 end
S[8]=function() boom(at(9,0)) return 1.2 end
S[9]=function() p("pillars %d (must be 0)",#muzilius_pillars) p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

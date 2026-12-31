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
-- does Haste shorten the pillar recharge? A stopwatch on the real refill at 0, 25 and 100 Haste (rank 5: 6 s without)
local heldId=nUtil.SPID("modifier_Beryl_Q_Held")
local function held() local m=nModifier.GetFirstModifierByGUID(T.m,heldId) return (m~=nil and m~=kObjIDNone) and nModifier.GetStackCount(m) or 0 end
if T.from and T.was and held()>T.was then p("Haste %.0f: one pillar back in %.2f s (what the script sees: %s)",nAttribute.GetAttributeValue(T.m,nAttributeType.Haste),now-T.from,tostring(beryl_seen)) T.from=nil end
T.was=held()
if not T.hook then T.hook=true local g=nAttribute.GetDerivedAttributeValue nAttribute.GetDerivedAttributeValue=function(o,a) local v=g(o,a) if a==nDerivedAttributeType.CooldownReductionPercent then beryl_seen=v end return v end end
S[1]=function() put(T.m,at(-9,-9)) put(T.e,at(0,18)) T.from=now cast(at(0,0)) return 7 end
S[2]=function() nAttribute.AddAttributeModifier(T.m,nAttributeType.Haste,25,nAttributeOp.kAdd) return .3 end
S[3]=function() T.from=now cast(at(9,0)) return 7 end
S[4]=function() nAttribute.AddAttributeModifier(T.m,nAttributeType.Haste,75,nAttributeOp.kAdd) return .3 end
S[5]=function() T.from=now cast(at(0,9)) return 7 end
-- the gap between two casts stays 1.5 s at 100 Haste [M 2026-12-31]
S[6]=function() T.g=now cast(at(-9,0)) return 1.2 end
S[7]=function() local n=held() cast(at(0,-9)) p("%s a second cast %.2f s after the first is refused (held %d, was %d)",held()==n and "ok   " or "WRONG",now-T.g,held(),n) T.n=n return .2 end
S[8]=function() p("%s still refused: held %d",held()==T.n and "ok   " or "WRONG",held()) return .2 end
S[9]=function() T.n=held() cast(at(0,-9)) return .3 end
S[10]=function() p("%s %.2f s after the first it goes: held %d, was %d",held()<T.n and "ok   " or "WRONG",now-T.g-.3,held(),T.n) p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

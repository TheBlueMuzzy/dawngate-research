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
-- E: misses beside a pillar, blows up the one under the cursor, full damage every time, everything cleaned up
local X=nUtil.SPID('ability_Muzilius_E_Explode')
local function boom(pos) T.hp=nGameObject.GetHitPoints(T.e) local r,w=nAbility.RequestAbility(X,T.m,kObjIDNone,pos,5,0,nAbilitySlot.E,kObjIDNone,true,false,nil) if not r then p("press refused: %s",tostring(w)) end return r end
local function lost() return T.hp-nGameObject.GetHitPoints(T.e) end
S[1]=function() put(T.m,at(-9,-9)) put(T.e,at(0,18)) cast(at(0,0)) return 1.7 end
S[2]=function() cast(at(9,0)) return 1.2 end
S[3]=function() put(T.e,at(4.5,5)) return .3 end
S[4]=function() boom(at(-5.5,0)) return .3 end
S[5]=function() p('5.5 m beside: pillars %d (must be 2) lost %.0f (must be 0)',#muzilius_pillars,lost()) nLocomotion.MoveToPointExact(T.m,at(-9,9)) return .4 end
S[6]=function() T.p0=nGameObject.GetPosition(T.m) boom(at(1.5,1)) return .3 end
S[7]=function() p('on it: pillars %d (must be 1) lost %.0f, he walked on %.1f m',#muzilius_pillars,lost(),dist(nGameObject.GetPosition(T.m),T.p0)) T.first=lost() put(T.m,at(-3,9)) return .2 end
S[8]=function() boom(at(9,0)) return .3 end
S[9]=function() p('second within 3 s: pillars %d (must be 0) lost %.0f = %.2f of the first (must be 1.00)',#muzilius_pillars,lost(),lost()/T.first)
  local f,n=nLocomotion.GetClosestPosition(T.m,at(0,0)) p('wall gone: %.2f m (must be 0), spots kept %d (must be 0)',dist(n,at(0,0)),#muzilius_spots) boom(at(0,0)) return .3 end
S[10]=function() p('nothing there: lost %.0f (must be 0)',lost()) put(T.m,at(-9,-9)) cast(at(9,0)) return 1.7 end
S[11]=function() put(T.m,at(-11,-10)) return .3 end
S[12]=function() T.p0=nGameObject.GetPosition(T.m) T.d=dist(T.p0,at(9,0)) boom(at(9,0)) return .5 end
S[13]=function() p('from %.1f m, too far: pillars %d (must be 1), he moved %.1f m',T.d,#muzilius_pillars,dist(nGameObject.GetPosition(T.m),T.p0)) put(T.m,at(-9,-9)) return .3 end
S[14]=function() T.d=dist(nGameObject.GetPosition(T.m),at(9,0)) boom(at(9,0)) return .5 end
S[15]=function() p('from %.1f m: pillars %d (must be 0)',T.d,#muzilius_pillars) p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

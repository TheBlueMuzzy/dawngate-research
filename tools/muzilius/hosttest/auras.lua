-- plays Q in a match of bots and prints what happens; ends with ALLDONE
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
S[1]=function() p('Q rank %s, aim %s, passive on',tostring(nAbility.GetAbilityRank(T.m,Q)),tostring(nModifier.AgentHasModifierMatchingGUID(T.m,nUtil.SPID('modifier_Muzilius_Q_Aim')))) put(T.m,at(-6,0)) put(T.e,at(1,0)) state('before') p('open spot gap %.2f',gap(at(0,0))) T.hp=nGameObject.GetHitPoints(T.e) cast(at(0,0)) return .75 end
S[2]=function() state('landed 1') p('damage to E %.1f (after its armor), wall gap %.2f',T.hp-nGameObject.GetHitPoints(T.e),gap(at(0,0))) put(T.m,at(-3.5,0)) put(T.e,at(3.5,0)) return .5 end
S[3]=function() state('both inside 1 circle') cast(at(7.4,0)) return 1 end
S[4]=function() put(T.m,at(3.7,0)) put(T.e,at(3.7,1)) return .5 end
S[5]=function() state('both between 2 pillars') put(T.m,at(-16,0)) put(T.e,at(-18,0)) return 1 end
S[6]=function() state('left 1 s ago') return 1 end
S[7]=function() state('left 2 s ago') for i=1,2 do T.n=(T.n or 1)+1 end cast(at(-16,8)) return 1 end
S[8]=function() put(T.m,at(-16,0)) cast(at(-16,-8)) return 1 end
S[9]=function() state('4 dropped') return 6 end
S[10]=function() state('refilled') put(T.m,at(-16,0)) cast(at(-24,0)) return 1.5 end
S[11]=function() state('5th') T.wait=0 return 5 end
S[12]=function() put(T.m,at(-16,0)) cast(at(-30,8)) return 1.5 end
S[13]=function() state('6th (limit 5, the first must go)') p('first spot gap %.2f',gap(at(0,0))) nGameObject.TakeDamage(kObjIDNone,T.m,99999,0,nDescriptors.IsTrueDamage,kZeroVector) return 1 end
S[14]=function() state('he is dead') return 14 end
S[15]=function() state('30 s after the last ones') return 9 end
S[16]=function() state('end') p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

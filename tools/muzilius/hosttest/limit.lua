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
local function state(w) local n=0 for _,x in ipairs(muzilius_pillars) do if not x.over then n=n+1 end end
  local l={} for i,x in ipairs(muzilius_pillars) do l[i]=string.format('(%.0f,%.0f)',x.pos.x-T.c.x,x.pos.y-T.c.y) end
  p('%s: t %.1f held %s standing %d %s alive %s',w,now-T.t0,tostring(held()),n,table.concat(l,' '),tostring(nGameObject.Exists(T.m) and nGameObject.IsAlive(T.m))) end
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

local function gap2(pos) local f,n=nLocomotion.GetClosestPosition(T.m,pos) return f and dist(n,pos) or -1 end
S[1]=function() for _,n in ipairs{'muzilius_circle','muzilius_speed','muzilius_slow','desecrator_default_ult_zombie_AOE_effect','no_such_thing'} do p('effect %s = %s',n,tostring(nUtil.GetAsset(n..'.ServerEventDef'))) end
  local shown=0 T.fx={} local c,d=nEffect.CreateEffect,nEffect.DestroyEffect
  nEffect.CreateEffect=function(stays,...) local e=c(stays,...) if stays and e then T.fx[tostring(e)]=true end return e end
  nEffect.DestroyEffect=function(o,x,e) T.fx[tostring(e)]=nil return d(o,x,e) end
  put(T.m,at(0,0)) cast(at(0,12)) return 1.7 end
S[2]=function() cast(at(8,8)) return 1.7 end
S[3]=function() cast(at(-8,8)) return 1.7 end
S[4]=function() cast(at(-12,-4)) return 1.7 end
S[5]=function() state('4 down') return 1.7 end
S[6]=function() cast(at(12,-4)) return 1.7 end
S[7]=function() state('5 down') p('first spot gap %.2f',gap2(at(0,12))) return 1 end
S[8]=function() cast(at(0,-12)) return 1.5 end
S[9]=function() state('6th: (0,12) must be gone') p('first spot gap %.2f, last spot gap %.2f',gap2(at(0,12)),gap2(at(0,-12)))
  nGameObject.TakeDamage(kObjIDNone,T.m,99999,0,nDescriptors.IsTrueDamage,kZeroVector) return .5 end
S[10]=function() state('just died: pillars must stay') return 15 end
S[11]=function() state('15 s after the last') return 3 end
S[12]=function() local n=0 for _ in pairs(T.fx) do n=n+1 end state('all over') p('pictures left %d, last spot gap %.2f',n,gap2(at(0,-12))) p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

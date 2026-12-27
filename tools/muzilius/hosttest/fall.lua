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
S[1]=function()
  local names={} for _,n in ipairs{'warning_7m','ring_speed_7m_100','glow_speed','glow_attack','break_7m'} do local a=nUtil.GetAsset('muzilius_'..n..'.ServerEventDef') names[tostring(a)]=n p('effect %s = %s',n,tostring(a)) end
  ability_Muzilius_Q_Pillar.lifespan={1,1,1,1,8} -- short, so the test ends within a minute
  T.fx={} local c,d=nEffect.CreateEffect,nEffect.DestroyEffect
  T.hits=0 nEffect.CreateEffect=function(stays,a,...) for _,n in ipairs{'sculptor_basic_impact_effect','muzilius_slam_60','muzilius_rocks_60','sculptor_earthShock_impact_effect'} do if a==nUtil.GetAsset(n..'.ServerEventDef') then T.seen=T.seen or {} T.seen[n]=(T.seen[n] or 0)+1 end end local e=c(stays,a,...) if stays and e then T.fx[tostring(e)]=names[tostring(a)] or 'other' end return e end
  nEffect.DestroyEffect=function(o,x,e) T.fx[tostring(e)]=nil return d(o,x,e) end
  local at0=nLocomotion.AttachObject T.moves=0
  nLocomotion.AttachObject=function(o,...) T.moves=T.moves+1 T.fall=o return at0(o,...) end
  put(T.m,at(-6,0)) put(T.e,at(6.6,0)) T.hp=nGameObject.GetHitPoints(T.e) cast(at(0,0)) T.c0=now T.n=0 return 0.01 end
S[2]=function() T.n=T.n+1
  local z='-' if T.fall and nGameObject.Exists(T.fall) then z=string.format('%.1f',nGameObject.GetPosition(T.fall).z-T.c.z) end
  p('%.2f s: E at %.2f m, crystal up %s hung on %d | pillars %d wall gap %.2f E lost %.0f E speed %.0f | %s',now-T.c0,dist(nGameObject.GetPosition(T.e),T.c),z,T.moves,#muzilius_pillars,gap(at(0,0)),T.hp-nGameObject.GetHitPoints(T.e),speed(T.e),fx())
  if now-T.c0<1.6 then T.step=1 end return 0.01 end
S[3]=function() p('hit at 6.6 m: lost %.0f, thud %d dust %d rocks %d hit %d (must be 1 1 5 1)',T.hp-nGameObject.GetHitPoints(T.e),T.seen.sculptor_basic_impact_effect or 0,T.seen.muzilius_slam_60 or 0,T.seen.muzilius_rocks_60 or 0,T.seen.sculptor_earthShock_impact_effect or 0) put(T.e,at(7.6,0)) return 2.2 end
S[4]=function() p('E at 7.6 m: speed %.0f (slowed: the aura is 10 m now)',speed(T.e)) put(T.e,at(6.6,0)) return .6 end
S[5]=function() p('E at 6.6 m: speed %.0f (must be slowed)',speed(T.e)) put(T.e,at(1,14)) cast(at(0,14)) return .35 end
S[6]=function() p('2nd in the air: %s',fx()) nGameObject.TakeDamage(kObjIDNone,T.m,99999,0,nDescriptors.IsTrueDamage,kZeroVector) return 1.5 end
S[7]=function() p('he died while it fell: pillars %d, E was 1 m from its middle, now %.2f m, speed %.0f | %s',#muzilius_pillars,dist(nGameObject.GetPosition(T.e),at(0,14)),speed(T.e),fx()) return 11 end
S[8]=function() p('all over: pillars %d, pictures left: [%s]',#muzilius_pillars,fx()) p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

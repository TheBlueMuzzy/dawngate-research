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
-- the last seconds: rank 5 pillar set to 6 s: the rings stay to the end, it shakes from 3 s on, flies off, and is taken away
S[1]=function() ability_Beryl_Q_Pillar.lifespan={1,1,1,1,6} T.look={} T.w={} T.t1=nil
  local c,d=nEffect.CreateEffect,nEffect.DestroyEffect
  nEffect.CreateEffect=function(stays,a,...) local e=c(stays,a,...) if stays and e then T.look[tostring(e)]=a==nUtil.GetAsset('beryl_ring_speed_9m_100.ServerEventDef') and 'his own' or a==nUtil.GetAsset('beryl_ring_speed_7m_25.ServerEventDef') and 'small' or a==nUtil.GetAsset('beryl_rune_speed_10m.ServerEventDef') and 'ring' or a==nUtil.GetAsset('beryl_glow_speed.ServerEventDef') and 'glow' or 'other' end return e end
  nEffect.DestroyEffect=function(o,x,e) T.look[tostring(e)]=nil return d(o,x,e) end
  local sa=nGameObject.SetAnimationState T.an={}
  nGameObject.SetAnimationState=function(o,s,...) local w=s==nUtil.SPID('beryl_pillar_speed_shake') and 'shake' or s==nUtil.SPID('beryl_pillar_speed_launch') and 'launch' if w then T.an[#T.an+1]=string.format('%s at %.1f',w,nGameSimulator.GetGameTime()-(T.t1 or 0)) T.rock=o end return sa(o,s,...) end
  put(T.m,at(-9,-9)) put(T.e,at(0,18)) cast(at(0,0)) return .3 end
S[2]=function() if #beryl_pillars==0 and not T.t1 then return end T.t1=T.t1 or now
  local r,g,b=0,0,0 for _,k in pairs(T.look) do if k=='small' then b=b+1 elseif k=='ring' then r=r+1 elseif k=='glow' then g=g+1 end end
  T.w[#T.w+1]=string.format('%.1f:%s%s%s',now-T.t1,r>0 and 'R' or '-',b>0 and 'b' or '-',g>0 and 'g' or '-')
  if #beryl_pillars>0 then T.step=1 return .05 end
  p('big ring R small blue b glow g by second: %s',table.concat(T.w,' ')) p('animations: %s (must be shake about 3, launch about 6) | the crystal is still there %s (must be true), wall gap %.2f (must be 0: open)',table.concat(T.an,', '),tostring(T.rock and nGameObject.Exists(T.rock)),gap(at(0,0))) return 1.2 end
S[3]=function() local n=0 for _,k in pairs(T.look) do if k~='his own' then n=n+1 end end p('left behind %d (must be 0), the crystal %s (must be false)',n,tostring(T.rock and nGameObject.Exists(T.rock))) p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

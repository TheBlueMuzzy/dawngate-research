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
-- his build (2026-12-27): does Haste shorten the pillar recharge, and do Decay and Subjugation trigger on Shatter?
local function cdr() return nAttribute.GetDerivedAttributeValue(T.m,nDerivedAttributeType.CooldownReductionPercent) end
S[1]=function() put(T.m,at(-9,-9)) put(T.e,at(0,18)) p("no Haste: cooldown reduction %.2f, recharge %.2f s",cdr(),6*(1-cdr()/100))
  nAttribute.AddAttributeModifier(T.m,nAttributeType.Haste,25,nAttributeOp.kAdd) return .3 end
S[2]=function() for _,h in ipairs({25,30,35}) do if h>25 then nAttribute.AddAttributeModifier(T.m,nAttributeType.Haste,5,nAttributeOp.kAdd) end p("Haste %d: cooldown reduction %.2f, recharge %.2f s, three take %.2f (first pillar gone at about 15.5)",h,cdr(),6*(1-cdr()/100),18*(1-cdr()/100)) end
  nModifier.RequestModifier(T.m,T.m,nUtil.SPID("modifier_Item_Legendary_OnAbility_PercentHealthDot"),kObjIDNone,1,kZeroVector,nil)
  nModifier.RequestModifier(T.m,T.m,nUtil.SPID("modifier_Item_Legendary_OnDamage_OutgoingDamageReduction"),kObjIDNone,1,kZeroVector,nil)
  cast(at(0,0)) return 1.7 end
S[3]=function() put(T.e,at(3,0)) T.hp=nGameObject.GetHitPoints(T.e) nAbility.RequestAbility(nUtil.SPID("ability_Muzilius_E_Explode"),T.m,kObjIDNone,at(0,0),5,0,nAbilitySlot.E,kObjIDNone,true,false,nil) return .3 end
local function on(n) local m=nModifier.GetFirstModifierByGUID(T.e,nUtil.SPID(n)) return m~=nil and m~=kObjIDNone end
S[4]=function() T.h2=nGameObject.GetHitPoints(T.e) p("Shatter lost %.0f, burning %s, Power Lock %s (both must be true)",T.hp-T.h2,tostring(on("modifier_Item_Legendary_OnAbility_PercentHealthDot_Dot")),tostring(on("modifier_Item_Legendary_OnDamage_OutgoingDamageReduction_Reduction"))) return 3.3 end
S[5]=function() p("burn after: %.0f of %.0f max Health",T.h2-nGameObject.GetHitPoints(T.e),nGameObject.GetMaxHitPoints(T.e)) p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

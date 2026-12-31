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
-- W: his screen is told the new colour each press, the icon follows
local function icon() return tostring(ability_Beryl_W_Aura[nAbilityFns.GetIcon]({myObjectID=T.m})):match("([^/]+)%.dds") end
local function arms() local l={} for _,k in ipairs({'teal','speed','heal','attack'}) do if T.on[tostring(nUtil.SPID('beryl_crystals_'..k))] then l[#l+1]=k end end return table.concat(l,' ') end
S[1]=function() T.on={} for _,k in ipairs({'teal','speed','heal','attack'}) do T.on[tostring(nUtil.SPID('beryl_crystals_'..k))]=true end
  beryl_arms={} T.real=type(nGameObject.SetMaterialOnOrOff) local was=nGameObject.SetMaterialOnOrOff
  nGameObject.SetMaterialOnOrOff=function(id,n,on) if same(id,T.m) then T.on[tostring(n)]=on end if was then local ok,e=pcall(was,id,n,on) if not ok then T.bad=e end end end
  ability_Beryl_W_Aura.Arms(T.m,now) T.msg={} nClient=nClient or {} nClient.GetMyPlayerObjectId=function() return T.m end
  nAbility.SendMessageToClientAbility=function(id,m) T.msg[#T.msg+1]=m.eventID local ok,e=pcall(modifier_Beryl_Q_Aim[nAbilityFns.ClientEvent],{eventID=m.eventID,myObjectID=T.m,forcefields={},forcefieldLocation=m.forcefieldLocation}) if not ok then T.bad=e end end
  p("start: %s, crystals %s (engine has the switch: %s)",icon(),arms(),T.real) T.i=0 press() return .3 end
S[2]=function() p("press: %s, crystals %s",icon(),arms()) T.i=T.i+1 if T.i<3 then press() T.step=1 end return .3 end
S[3]=function() p("both must be speed, heal, attack, speed; messages %s; error %s (nil)",table.concat(T.msg," "),tostring(T.bad)) p("ALLDONE") return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

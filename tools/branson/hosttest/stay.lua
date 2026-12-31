-- W's taunt: who is taunted stays and hits him until it is over, although he is told to walk away all the time (as a bot or a player does).
-- E = High Huntress's basic (16 m), F = Kahgen's (melee). First without the root (as it was on 2026-12-30), then as it is. Then the length by charge, and the cooldown
local TM=G'modifier_Branson_Taunt'
local function taunted(id) local m=nModifier.GetFirstModifierByGUID(id,TM) return m~=nil and m~=kObjIDNone end
local function flee() for _,x in ipairs{T.e,T.f} do pcall(nLocomotion.MoveToPointExact,x,at(x==T.e and 60 or 0,x==T.e and 0 or 60),false) end end
if T.fleeing then flee() end
if T.step==1 and not T.swap then T.swap=true   -- after common.lua has set its own basics
  local old=nAbility.GetAbilityGUIDFromSlot
  nAbility.GetAbilityGUIDFromSlot=function(o,l,k) if l==nAbilitySlot.Basic and T.e and same(o,T.e) then return G'ability_HighHuntress_Basic' end return old(o,l,k) end
  local add=nAttribute.AddAttributeModifier
  nAttribute.AddAttributeModifier=function(o,a,n,k) if T.noroot and a==AT.Immobilized then return add(o,a,0,k) end return add(o,a,n,k) end
  local mod=modifier_Branson_Passive[nAbilityFns.ModifyDamageIncoming]
  modifier_Branson_Passive[nAbilityFns.ModifyDamageIncoming]=function(q) local k=tostring(q.modifyDamageAttacker) T.n=T.n or {} T.n[k]=(T.n[k] or 0)+1 return mod(q) end
end
local function start(charge) wready() s().charge=charge full(T.b) put(T.b,0,0) put(T.e,7,0) put(T.f,0,3) T.n={} T.fleeing=false T.t=now T.ends=nil return .4 end
local function hits(x) return T.n[tostring(x)] or 0 end
local function watch(step) if s().bulwark~=nil and T.on==nil then T.on=now T.fleeing=true T.far=0 end
  if s().bulwark~=nil then T.far=math.max(T.far or 0,gap(T.b,T.f)) T.farE=math.max(T.farE or 0,gap(T.b,T.e)) T.step=step return .1 end end
S[1]=function() p('basic reach E %.2f F %.2f',modifier_Branson_Taunt.Reach(nAbility.GetAbilityGUIDFromSlot(T.e,nAbilitySlot.Basic)),modifier_Branson_Taunt.Reach(nAbility.GetAbilityGUIDFromSlot(T.f,nAbilitySlot.Basic))) T.noroot=true return start(0) end
S[2]=function() T.on,T.far,T.farE=nil,0,0 cast(W) return .4 end
S[3]=function() local r=watch(2) if r then return r end p('WITHOUT the root, %.1f s: F got %.1f m away, E %.1f m; hits by F %d, E %d',now-(T.on or now),T.far,T.farE,hits(T.f),hits(T.e)) T.noroot=false cast(W) return start(0) end
S[4]=function() T.on,T.far,T.farE=nil,0,0 cast(W) return .4 end
S[5]=function() local r=watch(4) if r then return r end T.short=now-T.on p('with it, %.1f s: F got %.1f m away, E %.1f m; hits by F %d, E %d',T.short,T.far,T.farE,hits(T.f),hits(T.e))
  ok(T.far<4.5 and T.farE<8,'both stay') ok(hits(T.f)>=1 and hits(T.e)>=1,'both hit him') ok(near(T.short,2.2,.3),'0 charge, rank 5: 2.2 s') local h=val(T.b,'Haste') ok(near(wleft(),4/(1+h/200),.3),'cooldown %.1f s (4, %.0f Haste)',wleft(),h) T.held=s().held return .5 end
S[6]=function() ok(not taunted(T.e) and not taunted(T.f) and gap(T.b,T.f)>3.2,'over: free, F walks off (%.1f m)',gap(T.b,T.f)) cast(W) return .1 end
S[7]=function() cast(W) return .2 end
S[8]=function() ok(s().held==T.held and s().bulwark==nil,'on cooldown: a tap does not swap') return start(100) end
S[9]=function() T.on,T.far,T.farE=nil,0,0 cast(W) return .4 end
S[10]=function() if s().bulwark~=nil then s().charge=math.min(s().charge,100) end local r=watch(9) if r then return r end p('100 charge: %.1f s, F %.1f m, E %.1f m; hits by F %d, E %d',now-T.on,T.far,T.farE,hits(T.f),hits(T.e)) ok(near(now-T.on,3,.3),'100 charge: 3.0 s') ok(T.far<4.5 and T.farE<8,'both stay for all of it') return start(0) end
S[11]=function() T.fleeing=false cast(W) return .5 end
S[12]=function() T.a=taunted(T.f) cast(W) return .4 end
S[13]=function() ok(T.a and not taunted(T.f) and val(T.f,'Immobilized')==0 and val(T.f,'Silence')==0,'letting go frees him: no root, no silence left') wready() cast(W) return .5 end
S[14]=function() ok(taunted(T.f),'and he can be taunted again right away') cast(W) end

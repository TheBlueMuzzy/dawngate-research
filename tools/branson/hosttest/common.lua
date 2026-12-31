-- shared by all tests: Branson T.b (team 1) and Desecrator T.e, Golem T.f (team 2), helpers, then the test's own steps S[1]...
local out={}
local function p(f,...) out[#out+1]=select('#',...)>0 and string.format(f,...) or f end
T=T or {step=0,at=0}
local now=nGameSimulator.GetGameTime()
local AT=nAttributeType
local function same(a,b) return tostring(a)==tostring(b) end
local function G(n) return nUtil.SPID(n) end
local Q,W,E,R=G'ability_Branson_Q_Slam',G'ability_Branson_W_Shields',G'ability_Branson_E_Pull',G'ability_Branson_R_Spin'
local slots={[tostring(Q)]=nAbilitySlot.Q,[tostring(W)]=nAbilitySlot.W,[tostring(E)]=nAbilitySlot.E,[tostring(R)]=nAbilitySlot.R}
local function pos(id) return nGameObject.GetPosition(id) end
local function dist(a,b) return math.sqrt((a.x-b.x)^2+(a.y-b.y)^2) end
local function gap(a,b) return dist(pos(a),pos(b)) end
local function at(dx,dy) return nVector.create(T.c.x+dx,T.c.y+dy,T.c.z) end
local function put(id,dx,dy) nLocomotion.TeleportToPositionAndFacing(id,at(dx,dy),kForwardVector) end
local function cast(g,where) if g==Q and branson and branson[tostring(T.b)] and branson[tostring(T.b)].shield then return modifier_Branson_Passive.PullBack(branson[tostring(T.b)]) end -- in a game the slot holds 'pull it back' then
  if g==Q and where and branson and branson[tostring(T.b)] then local m,b=modifier_Branson_Passive,branson[tostring(T.b)] -- held for the whole reach, let go now
    if nAbility.GetCooldownRemaining(T.b,Q)>0 then return false end
    m.KeyQ(b,nAbility.GetAbilityRank(T.b,Q),where) if b.twirl==nil then return false end
    b.twirl.since=b.twirl.since-9 m.Fling(b,where) return true end
  return nAbility.RequestAbility(g,T.b,kObjIDNone,where or pos(T.b),nAbility.GetAbilityRank(T.b,g),0,slots[tostring(g)],kObjIDNone,true,false,nil) end
local function hp(id) return nGameObject.GetHitPoints(id) end
local function full(id) local shot=nAttribute.CreateAttributeSnapshot_FromObject(id,Q) nGameObject.HealDamage(shot,id,99999,0,0,false,false,false,false) nAttribute.RemoveAttributeSnapshot(shot) end
local function val(id,n) return nAttribute.GetAttributeValue(id,AT[n]) end
local function s() return branson[tostring(T.b)] end
local function hurt(who,by,much,kind) local shot=nAttribute.CreateAttributeSnapshot_FromObject(by,Q)
  nGameObject.TakeDamage(shot,who,much,0,nDescriptors[kind],kZeroVector) nAttribute.RemoveAttributeSnapshot(shot) end
local function stun(who,by,secs) local t=nTable.CreateTable() nTable.SetTableValue(t,'duration',secs) nModifier.RequestModifier(who,by,G'modifier_Raider_E_Stun',kObjIDNone,1,kZeroVector,t) end
local function ok(good,f,...) p((good and 'ok   ' or 'WRONG ')..f,...) end
local function near(a,b,off) return math.abs(a-b)<=(off or 0.01) end
local function wleft() return nAbility.GetCooldownRemaining(T.b,W) end
local function wready() nAbility.SetCooldownRemaining(T.b,0,W) end   -- a hold puts W on cooldown
local S={}
S[0]=function()
  local spot=nVector.create(-89,47,0)
  local function make(noun,team,x,y) return nObjectManager.CreateObject(nUtil.GetAsset(noun),team,nVector.create(spot.x+x,spot.y+(y or 0),0),kIdentityQuaternion,1) end
  T.b=make('branson.Noun',1,0) T.e=make('desecrator.Noun',2,6) T.f=make('golem.Noun',2,6,6)
  local pg,ar=nPlayer.GetPlayerControlledObjectID,nAbility.GetAbilityRank
  nPlayer.GetPlayerControlledObjectID=function(i) if i==0 then return T.b elseif i==1 then return T.e elseif i==2 then return T.f end return pg(i) end
  local pc=nPlayer.IsPlayerControlledObject nPlayer.IsPlayerControlledObject=function(o) return same(o,T.b) or same(o,T.e) or same(o,T.f) or pc(o) end
  nAbility.GetAbilityRank=function(o,g) if same(o,T.b) then return same(g,R) and 3 or 5 end return ar(o,g) end
  local gs=nAbility.GetAbilityGUIDFromSlot nAbility.GetAbilityGUIDFromSlot=function(o,l,k) if l==nAbilitySlot.Basic then if same(o,T.e) then return G'ability_Desecrator_Basic' elseif same(o,T.f) then return G'ability_Raider_Basic' end end return gs(o,l,k) end
  local f,n=nLocomotion.GetClosestPosition(T.b,spot) T.c=f and n or spot
  nModifier.RequestModifier(T.b,T.b,G'modifier_Branson_Passive',kObjIDNone,1,kZeroVector,nil) return 1 end

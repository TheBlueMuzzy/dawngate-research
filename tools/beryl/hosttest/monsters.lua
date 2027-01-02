-- The landing, then Shatter, on a shaper, a minion, a Spirit Well worker, a small monster and a camp's big one. Landing: double to the monsters only.
-- Shatter: double to all but the shaper, no stun on minion and worker. The Power part too. Then: every number in her texts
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
local stunId=nUtil.SPID("modifier_Raider_E_Stun")
local function on(id) local m=nModifier.GetFirstModifierByGUID(id,stunId) return m~=nil and m~=kObjIDNone end
local function check(good,f,...) p((good and 'ok   ' or 'WRONG ')..f,...) end
local E,Q_=ability_Beryl_E_Explode,ability_Beryl_Q_Pillar
-- the blast before Armor: what the script asks for, listened to
if T.take==nil then T.take=nGameObject.TakeDamage nGameObject.TakeDamage=function(snap,who,much,part,...) if T.hits then local l=T.hits[tostring(who)] or {} T.hits[tostring(who)]=l l[#l+1]={much,part,({...})[1]} end return T.take(snap,who,much,part,...) end end
-- fresh ones for each: the landing may kill the small ones. name, who, landing times, Shatter times, stunned
local function crowd()
  local function make(noun,x,y) return nObjectManager.CreateObject(nUtil.GetAsset(noun..'.Noun'),2,at(x,y),kIdentityQuaternion,1) end
  put(T.e,at(4,3)) return {{'minion',make('Minion_Mortal_Melee',4,-3),1,2,false},{'worker',make('Titan_Node_Follower',0,5.5),1,2,false},{'small monster',make('Creep_Jungle_Ugger_Minor',-4,3),2,2,true},
    {'big monster',make('Creep_Jungle_Ugger_Major',-4,-3),2,2,true},{'shaper',T.e,1,1,true}} end
local function hit(what,k,base,part,times) local all=T.hits[tostring(k[2])] or {} local h={} for _,x in ipairs(all) do if (x[3]==Q_.descriptors or x[3]==E.descriptors) then h=x else p('  (%s was also hit by something else: %s, kind %s)',k[1],tostring(x[1]),tostring(x[3])) end end check(h[1]==base*times and h[2]~=nil and math.abs(h[2]-part*times)<.001,'%s, %s: %s damage (%d), %s of Power (%.2f)',what,k[1],tostring(h[1]),base*times,tostring(h[2]),part*times) end
S[1]=function() put(T.m,at(-9,-9)) T.k=crowd() T.hits={} cast(at(0,0)) return 1.2 end
S[2]=function() for _,k in ipairs(T.k) do hit('landing',k,Q_.damage[5],Q_.damageCoefficient,k[3]) end T.hits=nil T.k=crowd() return .3 end
S[3]=function() T.hits={} nAbility.RequestAbility(nUtil.SPID('ability_Beryl_E_Explode'),T.m,kObjIDNone,at(0,0),5,0,nAbilitySlot.E,kObjIDNone,true,false,nil) return .15 end
S[4]=function() for _,k in ipairs(T.k) do hit('Shatter',k,E.damage[5],E.damageCoefficient,k[4]) check(on(k[2])==k[5],'%s stunned: %s',k[1],tostring(on(k[2]))) end T.hits=nil return .2 end
S[5]=function()
  for _,x in ipairs({{ability_Beryl_Q_Pillar,5,{'damage','addDamage','monsters','lifespan','refill','held','standing'}},{ability_Beryl_W_Aura,5,{'carried','allySpeed','enemySlow','heal','addHeal','shredMost','allyAttack','enemyAttack'}},
    {ability_Beryl_E_Explode,5,{'damage','addDamage','stun','minions'}},{ability_Beryl_R_Slam,3,{'damage','addDamage','time','stronger'}},{modifier_Beryl_Passive,1,{'resist','stays'}}}) do
    for _,r in ipairs(x[2]>1 and {1,x[2]} or {1}) do
      local line,good={},true
      for _,k in ipairs(x[3]) do local q={myObjectID=T.m,rank=r,token=k} x[1][nAbilityFns.TranslateToken](q)
        if type(q.translatedToken)~='number' or (q.translatedToken==0 and string.sub(k,1,3)~='add') then good=false end line[#line+1]=k..'='..tostring(q.translatedToken) end
      check(good,'rank %d: %s',r,table.concat(line,' '))
    end
  end p('ALLDONE') return 99 end
if now>=T.at and S[T.step] then
  if T.step==0 and T.said then else T.said=T.step==0 end
  local ok,r=pcall(S[T.step]) if not ok then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  if r then T.step=T.step+1 T.at=now+r end
end
return table.concat(out,'\n')

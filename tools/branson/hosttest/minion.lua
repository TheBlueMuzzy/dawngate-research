-- minions and a jungle monster: taunt, hook, spin and charge must work on them without errors
S[1]=function()
  put(T.b,0,0) put(T.e,0,60) put(T.f,0,70)
  local function make(noun,x,y) local f,n=nLocomotion.GetClosestPosition(T.b,at(x,y)) return nObjectManager.CreateObject(nUtil.GetAsset(noun),2,f and n or at(x,y),kIdentityQuaternion,1) end
  T.m={make('Minion_Spirit_Melee.Noun',5,2),make('Minion_Spirit_Ranged.Noun',5,-2),make('Creep_Jungle_Boar_Medium.Noun',4,0)} return .5 end
local function show(w) local l={} for i,m in ipairs(T.m) do l[i]=nObjectManager.IsValidObject(m) and nGameObject.IsAlive(m) and string.format('%.1f m %.0f hp',gap(T.b,m),hp(m)) or 'dead' end p('%s: %s | he %.0f hp, charge %.1f',w,table.concat(l,' | '),hp(T.b),s().charge) end
S[2]=function() show('start') cast(W) return .55 end
S[3]=function() ok(s().bulwark~=nil,'bulwark up') show('taunted') return 1 end
S[4]=function() show('after 1.4 s') cast(W) return .5 end
S[5]=function() local c=s().charge hurt(T.b,T.m[1],100,'IsPhysicalDamage') ok(s().charge>c,'a minion hit builds charge: %.1f to %.1f',c,s().charge) for i,m in ipairs(T.m) do if nObjectManager.IsValidObject(m) then nLocomotion.TeleportToPositionAndFacing(m,at(5+2*i,0),kForwardVector) end end return .3 end
S[6]=function() show('lined up') cast(Q,at(16,0)) return 1.35 end
-- the pulls take shapers only [M]: a tenth of a second into each, E is hooked and nobody else is
-- everybody a pull took: the hook call itself is listened to, the rest works as always. (Kept in T: this file is read anew at every step)
local function listen() T.caught={} if T.hook==nil then T.hook=modifier_Branson_Passive.Hook modifier_Branson_Passive.Hook=function(s_,who,...) T.caught[tostring(who)]=true return T.hook(s_,who,...) end end end
local function hooked(who) return T.caught[tostring(who)]==true end
local function only(w) local n=0 for i,m in ipairs(T.m) do if nObjectManager.IsValidObject(m) and hooked(m) then n=n+1 end end ok(hooked(T.e),w..' takes the shaper') ok(n==0,w..' takes no minion or monster (%d of %d)',n,#T.m) end
local function line() for i,m in ipairs(T.m) do if nObjectManager.IsValidObject(m) and nGameObject.IsAlive(m) then full(m) nLocomotion.TeleportToPositionAndFacing(m,at(5+2*i,0),kForwardVector) end end end
S[7]=function() show('slammed') line() full(T.e) put(T.e,13,1) return .1 end
S[8]=function() listen() cast(Q) return .1 end
S[9]=function() only('Q') return 1 end
S[10]=function() show('after the pull') s().charge=100 cast(R) return .9 end
S[11]=function() put(T.b,0,0) line() full(T.e) put(T.e,13,1) return .1 end
S[12]=function() listen() T.h=hp(T.m[1]) s().spin.began=nGameSimulator.GetGameTime() cast(R) return .1 end
S[13]=function() only('R') return 1 end
S[14]=function() show('blasted') ok(s().spin==nil,'spin over') ok(not nObjectManager.IsValidObject(T.m[1]) or not nGameObject.IsAlive(T.m[1]) or hp(T.m[1])<T.h,'the blast still hurts minions') end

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
S[7]=function() show('slammed') T.g={} for i,m in ipairs(T.m) do T.g[i]=nObjectManager.IsValidObject(m) and nGameObject.IsAlive(m) and pos(m) or nil end cast(Q) return .3 end
S[8]=function() show('pulled') local far=0 for i,m in ipairs(T.m) do if T.g[i] and nObjectManager.IsValidObject(m) and nGameObject.IsAlive(m) then far=math.max(far,dist(T.g[i],pos(m))) end end ok(far<2.5,'minions and monsters stay where they are (%.1f m)',far) s().charge=100 cast(R) return 1 end
S[9]=function() show('spun') cast(R) return 1 end
S[10]=function() show('blasted') ok(s().spin==nil,'spin over') end

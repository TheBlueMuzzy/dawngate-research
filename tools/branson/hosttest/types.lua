-- types: spin, throw and E's smash all deal the type of the shield he isn't holding (1 physical, 2 magical); E smashes 2 m in front of him
local function watch() local m=modifier_Branson_Passive if T.real then return end T.real=m.Hit m.Hit=function(s,who,g,d,c,kind,...) T.hits[#T.hits+1]=kind return T.real(s,who,g,d,c,kind,...) end end
local function all(k) if #T.hits==0 then return false end for _,x in ipairs(T.hits) do if x~=k then return false end end return true end
S[1]=function() full(T.e) watch() T.hits={} s().held=1 put(T.b,0,0) put(T.e,12,0) put(T.f,40,0) cast(Q,at(12,0)) return 1.2 end
S[2]=function() full(T.e) ok(all(2),'Sentinel held, Q: magical (%d hits)',#T.hits) T.hits={} nAbility.SetCooldownRemaining(T.b,0,E) cast(E) return 1.2 end
S[3]=function() full(T.e) ok(all(2),'Sentinel held, E on the shield: magical (%d hits)',#T.hits) modifier_Branson_Passive.WipeShield(s()) s().held=2 T.hits={} nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,0,0) put(T.e,12,0) cast(Q,at(12,0)) return 1.2 end
S[4]=function() full(T.e) ok(all(1),'Sanctum held, Q: physical (%d hits)',#T.hits) modifier_Branson_Passive.WipeShield(s()) T.hits={} nAbility.SetCooldownRemaining(T.b,0,E) put(T.b,0,0) nLocomotion.TeleportToPositionAndFacing(T.b,at(0,0),nVector.create(1,0,0)) put(T.e,7,0) put(T.f,40,0) return .3 end
S[5]=function() full(T.e) T.x=hp(T.e) p('E pressed: %s, cooldown %.1f, shield %s',tostring(cast(E)),nAbility.GetCooldownRemaining(T.b,E),tostring(s().shield)) return .7 end
S[6]=function() ok(all(1),'Sanctum held, E alone: physical (%d hits)',#T.hits) ok(hp(T.e)<T.x-20,'7 m in front of him is hit (%.0f)',T.x-hp(T.e)) end

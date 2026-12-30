-- no basic attack while Q circles or flies out, clicked or begun just before; the spin's own first hit comes only after 0.5 s
T.n,T.qd=T.n or 1,T.qd or 0
local function told(up) T.n=T.n+1 modifier_Branson_Passive.Told(tostring(T.b),T.n,0,false,0,T.qd,up and T.qd or T.qd-1) end
local function press() nAbility.RequestAbility(Q,T.b,kObjIDNone,at(0,20),5,0,nAbilitySlot.Q,kObjIDNone,true,false,nil) end
local function hit() return nAbility.RequestAbility(G'ability_Branson_Basic',T.b,T.e,pos(T.e),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) end
local function fresh() modifier_Branson_Passive.WipeShield(s()) put(T.b,0,0) put(T.e,3,0) put(T.f,0,-30) s().charge=0 full(T.e) nAbility.SetCooldownRemaining(T.b,0,Q) nAbility.SetCooldownRemaining(T.b,0,G'ability_Branson_Basic') T.h=hp(T.e) end
S[1]=function() modifier_Branson_Passive.Told(tostring(T.b),1,0,false,0,0,0) fresh() hit() return .45 end
S[2]=function() ok(T.h-hp(T.e)>20,'without Q the attack lands: %.0f',T.h-hp(T.e)) put(T.b,0,-20) return 1.5 end
S[3]=function() fresh() T.qd=T.qd+1 told() press() return .08 end
S[4]=function() ok(s().twirl~=nil and val(T.b,'AutoAttackDisabled')>=1,'Q circles, attacks by himself are off') hit() return .34 end
S[5]=function() ok(s().twirl~=nil and s().twirl.hits==0 and hp(T.e)>=T.h-1,'clicked while Q circles: nothing (%.0f)',T.h-hp(T.e)) told(true) press() return .08 end
S[6]=function() ok(s().shield and s().shield.phase=='out','the shield flies') T.h=hp(T.e) hit() return .2 end
S[7]=function() ok(hp(T.e)>=T.h-1,'clicked while it flies: nothing') return 1 end
S[8]=function() nAbility.SetCooldownRemaining(T.b,0,G'ability_Branson_Basic') T.h=hp(T.e) ok(s().shield and s().shield.phase=='planted','planted') hit() return .45 end
S[9]=function() ok(T.h-hp(T.e)>20,'the shield is planted: he attacks again, %.0f',T.h-hp(T.e)) put(T.b,0,-20) return 1.5 end
S[10]=function() fresh() hit() return .06 end
S[11]=function() T.qd=T.qd+1 told() press() return .36 end
S[12]=function() ok(s().twirl~=nil and s().twirl.hits==0 and hp(T.e)>=T.h-1,'begun just before Q: it does not land (%.0f)',T.h-hp(T.e)) told(true) press() end

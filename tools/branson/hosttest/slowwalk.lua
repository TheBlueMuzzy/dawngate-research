-- E's slow in metres walked, and the charged basic with Power on top (100 Power): all of it grows, not only the base
local B=G'ability_Branson_Basic'
T.raw=T.raw or {}
local function walk() nLocomotion.MoveToPointExact(T.f,at(3,40),false) end
S[1]=function() nAttribute.AddAttributeModifier(T.b,AT.Power,100,nAttributeOp.kAdd) put(T.e,0,-40) put(T.b,0,0) put(T.f,3,0) s().charge=0 return .3 end
S[2]=function() walk() return .2 end
S[3]=function() T.a,T.t=pos(T.f),now return 1 end
S[4]=function() T.plain=dist(T.a,pos(T.f))/(now-T.t) nLocomotion.Stop(T.f) put(T.f,3,0) s().charge=100 return .3 end
S[5]=function() modifier_Branson_Passive.Smash(s(),5,pos(T.f)) walk() return .2 end
S[6]=function() T.a,T.t=pos(T.f),now return 1 end
S[7]=function() local v=dist(T.a,pos(T.f))/(now-T.t) ok(T.plain>5 and near(v/T.plain,.6,.05),'walks %.2f m/s, slowed %.2f = %.2f of it, should be .60',T.plain,v,v/T.plain) nLocomotion.Stop(T.f) return 1 end
local n=7
for _,c in ipairs({0,100}) do
  S[n+1]=function() full(T.f) put(T.b,0,0) put(T.f,3,0) nAbility.SetCooldownRemaining(T.b,0,B) s().charge=c T.h=hp(T.f)
    nAbility.RequestAbility(B,T.b,T.f,pos(T.f),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) return .3 end
  S[n+2]=function() T.raw[c]=T.h-hp(T.f) p('100 Power, %d charge: %.1f',c,T.raw[c]) if c>0 then ok(near(T.raw[100]/T.raw[0],1.3,.02),'%.3f times',T.raw[100]/T.raw[0]) end return 1.6 end
  n=n+2
end

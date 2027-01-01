-- charge in his basic attack (+30% at 100) and in E's slow (rank 5: 20 / 30 / 40% at 0 / 50 / 100 charge, rank 1: 10 / 20%; 1.5 s)
T.raw=T.raw or {}
local B=G'ability_Branson_Basic'
local function slowed() return val(T.f,'MovementSpeedPercentDecrease') end
local function speed() return val(T.f,'MovementSpeed') end
local n=0
for _,c in ipairs({0,50,100}) do
  S[n+1]=function() full(T.f) put(T.e,0,40) put(T.b,0,0) put(T.f,3,0) nAbility.SetCooldownRemaining(T.b,0,B) s().charge=c T.h=hp(T.f)
    nAbility.RequestAbility(B,T.b,T.f,pos(T.f),1,0,nAbilitySlot.Basic,kObjIDNone,true,false,nil) return .3 end
  S[n+2]=function() T.raw[c]=T.h-hp(T.f) p('basic at %d charge took %.1f (Power %.0f, level %s)',c,T.raw[c],val(T.b,'Power'),tostring(nGameObject.GetPlayerLevel(T.b)))
    if c>0 then ok(near(T.raw[c]/T.raw[0],1+.3*c/100,.02),'%.3f times the one at 0',T.raw[c]/T.raw[0]) else ok(T.raw[0]>20,'it lands') end put(T.b,0,-25) return 1.6 end
  n=n+2
end
for _,x in ipairs({{5,0,.2},{5,50,.3},{5,100,.4},{1,0,.1},{1,100,.2}}) do
  S[n+1]=function() full(T.f) put(T.b,0,0) put(T.f,3,0) put(T.e,0,40) s().charge=x[2] T.v=speed() modifier_Branson_Passive.Smash(s(),x[1],pos(T.f)) return .2 end
  S[n+2]=function() ok(near(slowed(),x[3],.011),'E rank %d at %d charge slows by %.3f, should be %.2f (speed %.2f -> %.2f)',x[1],x[2],slowed(),x[3],T.v,speed()) ok(near(val(T.e,'MovementSpeedPercentDecrease'),0,.001),'40 m away: not slowed') return 1 end
  S[n+3]=function() ok(slowed()>.05,'still slowed after 1.2 s') return .6 end
  S[n+4]=function() ok(near(slowed(),0,.001),'over after 1.8 s (%.3f)',slowed()) return .2 end
  n=n+4
end
-- cast for real, twice at once: the second renews, they don't add up
S[n+1]=function() full(T.f) put(T.b,0,0) put(T.f,4,0) s().charge=100 nAbility.SetCooldownRemaining(T.b,0,E) cast(E) return .5 end
S[n+2]=function() T.one=slowed() modifier_Branson_Passive.Smash(s(),5,pos(T.f)) return .2 end
S[n+3]=function() ok(T.one>.35 and slowed()<.42,'E cast: %.2f, and hit again at once: %.2f',T.one,slowed()) end

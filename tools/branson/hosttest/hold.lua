-- W held: the taunt and the hold end together, by time, by letting go, by a stun (F = Golem with Kahgen's basic; E is kept away: he silences)
local function taunted(id) local m=nModifier.GetFirstModifierByGUID(id,G'modifier_Branson_Taunt') return m~=nil and m~=kObjIDNone end
local function ready() s().immune,s().burstAt={},{} put(T.b,0,0) put(T.f,4,0) put(T.e,40,0) full(T.b) full(T.f) end
S[1]=function() ready() T.v=nAttribute.GetDerivedAttributeValue(T.b,nDerivedAttributeType.Movespeed) cast(W) return .7 end
S[2]=function() ok(s().bulwark~=nil and taunted(T.f),'held: Bulwark and taunt are on') p('speed %.2f, held %.2f',T.v,nAttribute.GetDerivedAttributeValue(T.b,nDerivedAttributeType.Movespeed)) return 1.1 end
S[3]=function() ok(s().bulwark~=nil and taunted(T.f),'1.4 s in: both still on (rank 5: 1.8 s)') return .7 end
S[4]=function() ok(s().bulwark==nil and not taunted(T.f),'2.1 s in: both over by themselves') cast(W) return .3 end
S[5]=function() ok(not s().w.down,'key up') ready() cast(W) return .8 end
S[6]=function() ok(taunted(T.f),'held again') T.h=hp(T.f) cast(W) T.t=now return 0 end
S[7]=function() if taunted(T.f) and now-T.t<1.5 then T.step=6 return .05 end p('let go after 0.4 s: free %.2f s later',now-T.t) ok(now-T.t<.7,'letting go ends the taunt') ok(hp(T.f)<T.h,'and bursts')
  local left=s().immune[tostring(T.f)]-now ok(left>5 and left<=6,'he can be taunted again in %.1f s',left) ready() cast(W) return .7 end
S[8]=function() ok(taunted(T.f),'held a third time') T.h=hp(T.f) stun(T.b,T.f,.5) T.t=now return .7 end
S[9]=function() ok(s().bulwark==nil and not taunted(T.f),'a stun ends both') ok(hp(T.f)>=T.h-1,'without a burst') cast(W) end

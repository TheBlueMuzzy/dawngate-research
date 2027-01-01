-- E with a planted shield 20 m ahead: he lands at about 18 m; which way the half circle goes
local n=0
for _,x in ipairs({{24,0,3,0,true,'cursor near where he started, enemy past the shield'},{14,0,14,0,true,'enemy this side of the shield, cursor on it'},{24,0,-10,0,false,'cursor pointed the other way, enemy past the shield'},{24,0,22,3,true,'cursor at the shield'}}) do
  S[n+1]=function() if s().shield then modifier_Branson_Passive.PullBack(s()) end put(T.f,0,-50) put(T.e,0,-60) put(T.b,0,0) return 1.5 end
  S[n+2]=function() nAbility.SetCooldownRemaining(T.b,0,Q) nAbility.SetCooldownRemaining(T.b,0,E) put(T.b,0,0) cast(Q,at(20,0)) return 1.2 end
  S[n+3]=function() put(T.f,x[1],x[2]) full(T.f) s().charge=0 return .2 end
  S[n+4]=function() T.h=hp(T.f) cast(E,at(x[3],x[4])) return .9 end
  S[n+5]=function() ok((T.h-hp(T.f)>20)==x[5],'%s: %s (%.0f), he is at %.1f',x[6],x[5] and 'hit' or 'not hit',T.h-hp(T.f),dist(pos(T.b),at(0,0))) return .1 end
  n=n+5
end

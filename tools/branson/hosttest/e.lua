-- E without a planted shield: he smashes where he stands; with one, he goes to it
S[1]=function() full(T.e) full(T.f) put(T.b,0,0) put(T.e,3,0) put(T.f,20,0) nAbility.SetCooldownRemaining(T.b,0,E) T.h,T.g=hp(T.e),hp(T.f) cast(E) return 1 end
S[2]=function() ok(hp(T.e)<T.h,'no shield planted: E next to him is hit (%.0f)',T.h-hp(T.e)) ok(hp(T.f)>=T.g-1,'F 20 m away is not (%.0f)',T.g-hp(T.f))
  ok(dist(pos(T.b),at(0,0))<1.5,'he stands where he stood (%.1f m)',dist(pos(T.b),at(0,0))) ok(nAbility.GetCooldownRemaining(T.b,E)>3,'the cooldown runs: %.1f s',nAbility.GetCooldownRemaining(T.b,E)) return .1 end
S[3]=function() full(T.e) T.h=hp(T.e) cast(E) return 1 end
S[4]=function() ok(hp(T.e)>=T.h-1,'on cooldown: nothing') nAbility.SetCooldownRemaining(T.b,0,E) nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,at(20,0)) return 1.2 end
S[5]=function() ok(s().shield and s().shield.phase=='planted','the shield is planted') full(T.f) T.g=hp(T.f) cast(E) return 1.2 end
S[6]=function() ok(gap(T.b,T.f)<6,'with a shield planted he is at it: %.1f m from F',gap(T.b,T.f)) ok(hp(T.f)<T.g,'and hits F there (%.0f)',T.g-hp(T.f)) end

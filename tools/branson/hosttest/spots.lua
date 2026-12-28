-- the ult's double hook from eight sides, the enemy 18 m away: does it come from everywhere?
S[1]=function() T.i=(T.i or 0)+1 full(T.b) full(T.e) put(T.b,0,0) put(T.f,60,60) local a=T.i*math.pi/4 put(T.e,18*math.cos(a),18*math.sin(a)) s().charge=52 return .15 end
S[2]=function() T.g=gap(T.b,T.e) cast(R) return .3 end
S[3]=function() full(T.e) s().charge=5 cast(R) return .1 end
S[4]=function() local m=nModifier.GetFirstModifierByGUID(T.e,G'modifier_Branson_Hook') T.m=string.format('%.1f m, hook on %s',gap(T.b,T.e),tostring(m~=nil and m~=kObjIDNone)) return .5 end
S[5]=function() ok(gap(T.b,T.e)<4,'side %d: from %.1f m, then %s, to %.1f m, spin %s, alive %s',T.i,T.g,T.m,gap(T.b,T.e),tostring(s().spin~=nil),tostring(nGameObject.IsAlive(T.e))) if T.i<8 then T.step=0 end return .2 end

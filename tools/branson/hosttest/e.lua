-- E without a planted shield: he smashes where he stands; with one, he goes to it
S[1]=function() full(T.e) full(T.f) put(T.b,0,0) put(T.e,3,0) put(T.f,20,0) nAbility.SetCooldownRemaining(T.b,0,E) T.h,T.g=hp(T.e),hp(T.f) cast(E) return 1 end
S[2]=function() ok(hp(T.e)<T.h,'no shield planted: E next to him is hit (%.0f)',T.h-hp(T.e)) ok(hp(T.f)>=T.g-1,'F 20 m away is not (%.0f)',T.g-hp(T.f))
  ok(dist(pos(T.b),at(0,0))<1.5,'he stands where he stood (%.1f m)',dist(pos(T.b),at(0,0))) ok(nAbility.GetCooldownRemaining(T.b,E)>2.4,'the cooldown runs: %.1f s (4 at rank 5, 1 s ago)',nAbility.GetCooldownRemaining(T.b,E)) return .1 end
S[3]=function() full(T.e) T.h=hp(T.e) cast(E) return 1 end
S[4]=function() ok(hp(T.e)>=T.h-1,'on cooldown: nothing') nAbility.SetCooldownRemaining(T.b,0,E) nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,at(20,0)) return 1.65 end
S[5]=function() ok(s().shield and s().shield.phase=='planted','the shield is planted') full(T.f) T.g=hp(T.f) cast(E) return 1.2 end
S[6]=function() ok(gap(T.b,T.f)<6,'with a shield planted he is at it: %.1f m from F',gap(T.b,T.f)) ok(hp(T.f)<T.g,'and hits F there (%.0f)',T.g-hp(T.f)) end
-- pressed while the shield still flies, aimed nowhere near it; then from much farther than his Q reaches
S[7]=function() put(T.b,0,0) nAbility.SetCooldownRemaining(T.b,0,E) nAbility.SetCooldownRemaining(T.b,0,Q) if s().shield then modifier_Branson_Passive.PullBack(s()) end return 1.5 end
S[8]=function() nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,at(20,0)) return .1 end
S[9]=function() p('E pressed while it is %s',s().shield and s().shield.phase or 'gone') cast(E,at(-20,0)) return 1.2 end
S[10]=function() ok(dist(pos(T.b),at(20,0))<4,'he leapt to it: %.1f m from it',dist(pos(T.b),at(20,0))) nAbility.SetCooldownRemaining(T.b,0,E) T.l=s().shield and s().shield.pos
  for _,d in ipairs({34,32,30,28}) do for i=0,35 do local a=i*math.pi/18 local x=T.l and nVector.create(T.l.x+math.cos(a)*d,T.l.y+math.sin(a)*d,T.l.z) if x and not T.x and modifier_Branson_Passive.Free(s().shield.object,nVector.create(math.cos(a),math.sin(a),0),d)>=d then T.x=x end end end
  ok(T.x~=nil,'a free line to it, %.0f m long',T.x and dist(T.x,T.l) or -1) if T.x then nGameObject.SetPosition(T.b,T.x) end return .4 end
S[11]=function() ok(s().shield and s().shield.phase=='planted','the shield stays when he is far away') cast(E,T.x) return 1.8 end
S[12]=function() ok(dist(pos(T.b),T.l)<4,'and he leapt all the way: %.1f m from it',dist(pos(T.b),T.l)) end
-- pressed while the shield flies home: no smash until he has it
S[13]=function() put(T.b,0,0) if s().shield then modifier_Branson_Passive.PullBack(s()) end return 1.6 end
S[14]=function() full(T.e) put(T.e,2,0) put(T.f,0,25) nAbility.SetCooldownRemaining(T.b,0,E) nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,at(24,0)) return 1.65 end
S[15]=function() cast(Q) return .1 end
S[16]=function() T.h=hp(T.e) p('E pressed while it is %s',s().shield and s().shield.phase or 'gone') cast(E) return .2 end
S[17]=function() ok(s().shield==nil or hp(T.e)>=T.h-1,'no smash before it is home') return 1 end
S[18]=function() ok(hp(T.e)<T.h,'then the smash (%.0f)',T.h-hp(T.e)) end

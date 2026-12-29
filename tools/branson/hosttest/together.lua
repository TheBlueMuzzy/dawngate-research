-- do the hooked move WITH the shield? Two enemies: E next to it, F on its way home; a look every step of the match
S[1]=function() nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,0,0) put(T.e,0,25) put(T.f,0,-25) cast(Q,at(24,0)) return 1.15 end
S[2]=function() put(T.e,22,0.5) put(T.f,12,0.8) T.log={} return .15 end
S[3]=function() cast(Q) T.t0=now T.fast=true return 0 end
S[4]=function() local x=s().shield
  if x and x.phase=='back' and x.object then T.log[#T.log+1]={now-x.start,pos(x.object).x-T.c.x,pos(T.e).x-T.c.x,pos(T.f).x-T.c.x} end
  if now-T.t0<1.0 then T.step=3 return 0 end return .1 end
S[5]=function() local worst=0
  for _,l in ipairs(T.log) do p('%.3f s: shield %.1f, E %.1f, F %.1f',l[1],l[2],l[3],l[4]) if l[1]>.1 then worst=math.max(worst,math.abs(l[2]-l[3])) end end
  ok(worst<1.6 and #T.log>3,'E is never more than %.1f m from the shield (%d looks)',worst,#T.log)
  ok(gap(T.b,T.e)<4 and gap(T.b,T.f)<4,'both end in front of him: %.1f and %.1f m',gap(T.b,T.e),gap(T.b,T.f)) end

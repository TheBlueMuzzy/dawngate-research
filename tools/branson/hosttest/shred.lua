-- shred: a whole spin from 100 charge, held to the end: how long, how many hits, and how much shred after each
S[1]=function() put(T.b,0,0) put(T.e,5,0) put(T.f,0,40) full(T.e) s().charge=100 cast(R) T.t0=nGameSimulator.GetGameTime() T.last=0 T.n=0 T.h=hp(T.e) return .02 end
for i=2,140 do S[i]=function() if T.done then return .001 end
  local t=nGameSimulator.GetGameTime()-T.t0 local h=T.h-hp(T.e)
  if h>T.last+1 then T.n=T.n+1 T.last=h p('hit %d at %.2f s: shred %.1f%%, charge %.0f',T.n,t,-100*val(T.e,'ArmorReductionPercentDecrease'),s().charge) ok(near(-val(T.e,'ArmorReductionPercentDecrease'),math.min(8,T.n)/32,.002),'an even step') end
  if s().spin==nil or s().spin.ending~=nil then T.done=true ok(near(t,4,.15),'the spin lasted %.2f s, %d hits',t,T.n) end return .04 end end

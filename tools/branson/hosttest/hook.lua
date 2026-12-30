-- the hook alone: twelve places an enemy can stand (he is at 0,0, the shield lands at 20,0) and Branson walking off while they fly
local spots={{19,0,true},{17.5,0,true},{17,1.5,true},{17,-2,true},{20,1.5,true},{19.6,0,true},{12,1.5,true},{5,-1,true},{21,0,false},{20,3.5,true},{12,4,false},{18,-4,false},{10,3.5,true},{8,-3.5,true}}
S[1]=function() T.i=(T.i or 0)+1 local a=spots[T.i] nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,0,0) put(T.f,0,20) put(T.e,0,14) cast(Q,at(20,0)) return 1.50 end
S[2]=function() local a=spots[T.i] T.h=hp(T.e) put(T.e,a[1],a[2]) return .12 end
S[3]=function() T.w=s().shield and string.format('shield %.1f, he %.1f %.1f',dist(s().shield.pos,T.c),pos(T.e).x-T.c.x,pos(T.e).y-T.c.y) or 'no shield' cast(Q) return .25 end
S[4]=function() if T.i%2==0 then put(T.b,0,3) end return .8 end
S[5]=function() local a,g=spots[T.i],gap(T.b,T.e) ok((g<5.7)==a[3],'enemy at %.1f, %.1f%s: %.1f m from him (%s) %s',a[1],a[2],T.i%2==0 and ', he moved 3 m' or '',g,a[3] and 'hooked' or 'free',T.w) if T.i<#spots then T.step=0 end return .4 end
S[6]=function() nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,0,0) put(T.e,24.5,0) put(T.f,25,4) T.h,T.k=hp(T.e),hp(T.f) cast(Q,at(40,0)) return 1.00 end
S[7]=function() T.t=now return .3 end
S[8]=function() p('aimed too far: lands %.1f m out, %s, E took %.0f, F (4 m beside) %.0f',s().shield and dist(s().shield.pos,T.c) or -1,s().shield and s().shield.phase or '-',T.h-hp(T.e),T.k-hp(T.f)) return .1 end

S[1]=function() put(T.b,-14,0) put(T.e,-2,0) put(T.f,6,0) T.o=modifier_Branson_Passive.Hook modifier_Branson_Passive.Hook=function(a,b,c) local r=T.o(a,b,c) T.n=(T.n or '')..tostring(same(b,T.e) and 'E' or 'F')..tostring(r)..' ' return r end return .3 end
S[2]=function() p('b at %.1f, gaps %.1f %.1f',pos(T.b).x-T.c.x,gap(T.b,T.e),gap(T.b,T.f)) T.o(s(),T.e,45) T.o(s(),T.f,45) return .8 end
S[3]=function() p('straight hook from 12 and 20 m: %.1f %.1f',gap(T.b,T.e),gap(T.b,T.f)) put(T.b,0,0) put(T.e,3,0) put(T.f,6,0) return .3 end
S[4]=function() cast(Q,at(12,0)) return .8 end
S[5]=function() put(T.b,-14,0) return .03 end
S[6]=function() for i=1,1 do local x=s().shield p('t0 phase %s long %s to %.1f',x and x.phase or 'gone',tostring(x and x.long),x and x.to and x.to.x-T.c.x or 0) end return .3 end
S[7]=function() local x=s().shield p('t1 phase %s, shield at %.1f, hooks %s',x and x.phase or 'gone',x and pos(x.object).x-T.c.x or 0,tostring(T.n)) return .8 end
S[8]=function() p('hooks %s, E %.1f F %.1f',tostring(T.n),gap(T.b,T.e),gap(T.b,T.f)) end

-- one pull scoops up everybody on its way home: E stands 6 m from him, F at the shield, 20 m out. And how the shield stands and grows
S[1]=function() put(T.b,0,0) put(T.e,6,1) put(T.f,18.5,-1) modifier_Branson_Passive.Throw(s(),nVector.create(1,0,0),20,5) return .15 end
S[2]=function() ok(nGameObject.GetScale(s().shield.object)==1,'in the air it is small') return .75 end
S[3]=function() local x=s().shield local f=nGameObject.GetFacing(x.object) ok(x.phase=='planted' and nGameObject.GetScale(x.object)==2,'planted it is twice as large') ok(math.abs(f.y-1)<.01,'turned a quarter: front where it flew') ok(x.broken~=nil,'the ground is broken')
 put(T.e,6,1) put(T.f,18.5,-1) modifier_Branson_Passive.PullBack(s()) return .12 end
S[4]=function() ok(gap(T.b,T.e)>5 and gap(T.b,T.f)<18,'on the way: F is hooked (%.1f m), E waits (%.1f m)',gap(T.b,T.f),gap(T.b,T.e)) return .9 end
S[5]=function() ok(gap(T.b,T.e)<4.5 and gap(T.b,T.f)<4.5,'both are with him: E %.1f m, F %.1f m',gap(T.b,T.e),gap(T.b,T.f)) ok(s().shield==nil,'the shield is back on his arm') end

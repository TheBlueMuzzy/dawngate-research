-- walls: finds a wall with free ground behind it. Q past it, a body in the way, a hook with the wall between
local F=function(id,far) return modifier_Branson_Passive.Free(id,nVector.create(T.x,T.y,0),far) end
local function on(d) return at(T.x*d,T.y*d) end
local function putOn(id,d) put(id,T.x*d,T.y*d) end
local function along() return (pos(T.e).x-T.c.x)*T.x+(pos(T.e).y-T.c.y)*T.y end
S[1]=function() put(T.b,0,0) put(T.e,0,3) put(T.f,3,3) return .3 end
S[2]=function() for i=0,71 do if not T.o then local a=i*math.pi/36 T.x,T.y=math.cos(a),math.sin(a) T.w=F(T.b,26)
    if T.w>5 and T.w<25 then for d=2,24 do if not T.o then local q=on(T.w+d) local f,n=nLocomotion.GetClosestPosition(T.b,q) if f and dist(n,q)<.1 then T.o=T.w+d end end end end end end
  ok(T.o~=nil,'a wall %.1f m away, free ground again at %.1f m',T.w,T.o or -1) if not T.o then T.step=99 return .1 end putOn(T.e,5) return .2 end
S[3]=function() ok(near(F(T.b,26),T.w,.6),'an enemy in the way is no wall (%.1f)',F(T.b,26)) nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,on(26)) return 1.55 end
S[4]=function() local x=s().shield ok(x and near(dist(x.pos,T.c),T.w,1),'Q past it lands %.1f m out',x and dist(x.pos,T.c) or -1) return .1 end
S[5]=function() modifier_Branson_Passive.PullBack(s()) return 1 end
S[6]=function() nAbility.SetCooldownRemaining(T.b,0,Q) putOn(T.b,0) putOn(T.e,0) put(T.e,-T.y*7,T.x*7) cast(Q,on(3)) return 1.55 end
S[7]=function() putOn(T.b,T.o+1) putOn(T.e,4) return .3 end
S[8]=function() T.a=along() T.g=F(T.e,T.o-3) p('he is behind the wall, the shield before it: the enemy can be dragged %.1f m',T.g) cast(Q) return 1.3 end
S[9]=function() ok(s().shield==nil,'the shield is home') ok(along()>T.a+1 and along()<T.w+1.2,'the enemy was let go at the wall: %.1f m along, wall at %.1f',along(),T.w) end

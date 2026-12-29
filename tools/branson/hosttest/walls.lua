-- walls: finds a wall near the test spot by looking round, then Q past it, E with it between, and a hook dragged into it
local function spot(a,d) return nVector.create(T.c.x+math.cos(a)*d,T.c.y+math.sin(a)*d,T.c.z) end
S[1]=function() put(T.b,0,0) put(T.e,0,3) put(T.f,3,3)
  for i=0,71 do local a=i*math.pi/36 local w=modifier_Branson_Passive.Walls(T.b,T.c,spot(a,26))
    if w[1]~=nil and w[1]>=6 and w[1]<=22 and (T.w==nil or w[1]<T.w) then T.a,T.w=a,w[1] end end
  ok(T.a~=nil,'a wall %.1f m away',T.w or -1) if T.a==nil then T.step=99 return .1 end
  nAbility.SetCooldownRemaining(T.b,0,Q) cast(Q,spot(T.a,26)) return 1 end
S[2]=function() local x=s().shield ok(x and near(dist(x.pos,T.c),T.w,1),'Q past it lands %.1f m out, the wall is at %.1f',x and dist(x.pos,T.c) or -1,T.w)
  ok(#modifier_Branson_Passive.Walls(T.b,T.c,x and x.pos or T.c)==0,'and on this side of it') end

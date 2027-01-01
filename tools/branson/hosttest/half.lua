-- E: a half circle towards the cursor whatever way he looks, 9.5 m; W does not slow him; the cast the game sends with the first level-up is not heard
local function go(ang,far,side) local a=ang*math.pi/180 put(T.f,math.cos(a)*far,math.sin(a)*far) end
local n=0
for _,x in ipairs({{0,9,0,true,'straight ahead, 9 m'},{0,9,180,false,'behind, 9 m'},{90,9,90,true,'cursor to the side, he looks elsewhere'},{180,5,180,true,'cursor behind him'},{180,5,0,false,'cursor behind, enemy in front'},{0,8,80,true,'80 degrees off'},{0,8,110,false,'110 degrees off'},{0,11.5,0,false,'11.5 m ahead'}}) do
  S[n+1]=function() full(T.f) put(T.e,0,-60) put(T.b,0,0) go(x[3],x[2]) s().charge=0 nAbility.SetCooldownRemaining(T.b,0,E) return .3 end
  S[n+2]=function() T.h=hp(T.f) local a=x[1]*math.pi/180 cast(E,at(math.cos(a)*6,math.sin(a)*6)) return .5 end
  S[n+3]=function() ok((T.h-hp(T.f)>20)==x[4],'%s: %s (%.0f)',x[5],x[4] and 'hit' or 'not hit',T.h-hp(T.f)) return .1 end
  n=n+3
end
S[n+1]=function() put(T.b,0,0) put(T.f,30,0) put(T.e,0,-60) s().charge=0 wready() cast(W) return .5 end
S[n+2]=function() ok(s().bulwark~=nil and near(val(T.b,'MovementSpeedPercentDecrease'),0),'W held: not slowed (%.2f)',val(T.b,'MovementSpeedPercentDecrease')) cast(W) return 1 end
-- learned a moment ago: rank 0 was seen last
for i,g in ipairs({E,Q}) do local m=n+2+(i-1)*3
  S[m+1]=function() put(T.f,4,0) full(T.f) nAbility.SetCooldownRemaining(T.b,0,g) s().ranks[tostring(g)]={rank=0,at=-9} T.h=hp(T.f) if g==E then cast(E,at(5,0)) else modifier_Branson_Passive.KeyQ(s(),1,at(5,0)) end return .35 end
  S[m+2]=function() ok(hp(T.f)>=T.h-1 and s().twirl==nil and nAbility.GetCooldownRemaining(T.b,g)<=0,'%s with its first level-up: nothing, no cooldown',g==E and 'E' or 'Q') return .3 end
  S[m+3]=function() if g==E then cast(E,at(5,0)) else modifier_Branson_Passive.KeyQ(s(),1,at(5,0)) end return .4 end
end
S[n+9]=S[n+8]
S[n+6],S[n+7],S[n+8]=function() ok(T.h-hp(T.f)>20,'half a second later E works') put(T.f,4,0) full(T.f) nAbility.SetCooldownRemaining(T.b,0,Q) s().ranks[tostring(Q)]={rank=0,at=-9} modifier_Branson_Passive.KeyQ(s(),1,at(5,0)) return .1 end,
 function() ok(s().twirl==nil,'Q with its first level-up: nothing') return .45 end,
 function() modifier_Branson_Passive.KeyQ(s(),1,at(5,0)) ok(s().twirl~=nil,'half a second later Q works') end
S[n+9]=nil

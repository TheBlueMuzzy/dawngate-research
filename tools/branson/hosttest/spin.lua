-- Q held: the hits while it circles, the reach that grows, the throw to the cursor, stuck, pulled back. Told by the launcher's file and by presses alone
T.n,T.qd,T.qu=T.n or 1,T.qd or 0,T.qu or 0   -- in T: this file runs anew for every step
local function told() T.n=T.n+1 modifier_Branson_Passive.Told(tostring(T.b),T.n,0,false,0,T.qd,T.qu) end
local function press(x,y) nAbility.RequestAbility(Q,T.b,kObjIDNone,at(x,y),5,0,nAbilitySlot.Q,kObjIDNone,true,false,nil) end
local function landed() return s().shield and dist(s().shield.pos,T.o) or -1 end
local function go() T.o=pos(T.b) nAbility.SetCooldownRemaining(T.b,0,Q) end
S[1]=function() modifier_Branson_Passive.Told(tostring(T.b),1,0,false,0,0,0) told() put(T.b,0,0) put(T.e,4,0) put(T.f,0,20) go() T.h,T.k=hp(T.e),hp(T.f) T.qd=1 told() press(20,0) return .15 end
S[2]=function() ok(s().twirl~=nil and s().shield==nil,'held: it circles') T.x=T.h-hp(T.e) ok(T.x>5,'a hit at once: %.0f',T.x) ok(T.x>0 and s().twirl.kind==2,'the circling shield is Sanctum') return .95 end
S[3]=function() told() ok(near((T.h-hp(T.e))/T.x,3,.3),'after 1.1 s three hits: %.0f',T.h-hp(T.e)) ok(hp(T.f)>=T.k-1,'20 m away: nothing') cast(E) return .5 end
S[4]=function() told() ok(s().twirl~=nil,'E does nothing in it') T.qu=1 told() press(60,0) return .12 end
S[5]=function() told() ok(s().twirl==nil and s().shield and s().shield.phase=='out','let go: it flies') ok(near(landed(),26.5,1.5),'cursor too far, full reach: %.1f m',landed()) ok(nAbility.GetCooldownRemaining(T.b,G'ability_Branson_Q_Back')>.7,'stuck for %.2f s',nAbility.GetCooldownRemaining(T.b,G'ability_Branson_Q_Back')) return .5 end
S[6]=function() told() ok(s().shield and s().shield.phase=='planted','landed') modifier_Branson_Passive.PullBack(s()) return .15 end
S[7]=function() told() ok(s().shield and s().shield.phase=='planted','pulled at once: still stuck') return .8 end
S[8]=function() told() ok(s().shield==nil,'home') go() T.qd=2 told() press(20,0) return .75 end
S[9]=function() T.qu=2 told() press(60,0) return .1 end
S[10]=function() told() ok(near(landed(),13.5,2.5),'half the time, half the reach: %.1f m',landed()) return 1.3 end
S[11]=function() told() modifier_Branson_Passive.PullBack(s()) return .9 end
S[12]=function() told() go() T.qd=3 told() press(20,0) return 1.6 end
S[13]=function() T.qu=3 told() press(10,0) return .1 end
S[14]=function() told() ok(near(landed(),10,.6),'the cursor inside the circle: right there, %.1f m',landed()) return 1.3 end
S[15]=function() told() T.qd=4 told() s().q.deaf=nGameSimulator.GetGameTime()+.4 modifier_Branson_Passive.PullBack(s()) return .8 end
S[16]=function() T.qu=4 told() go() press(10,0) return .2 end
S[17]=function() told() ok(s().twirl==nil and s().shield==nil,'letting go of the pull starts no spin (%s, %s)',tostring(s().twirl~=nil),s().shield and s().shield.phase or 'home') go() T.qd=5 told() press(20,0) return .3 end
S[18]=function() told() ok(s().twirl~=nil,'spinning') stun(T.b,T.e,.5) return .2 end
S[19]=function() told() ok(s().twirl==nil and s().shield==nil and nAbility.GetCooldownRemaining(T.b,Q)<=1,'stunned: broken off, %.1f s',nAbility.GetCooldownRemaining(T.b,Q)) return 1 end
S[20]=function() T.qu=5 told() go() T.qd=6 told() press(20,0) return .1 end
S[21]=function() T.qu=6 told() return .6 end
S[22]=function() ok(s().twirl==nil and s().shield~=nil,'up, and its press got lost: thrown all the same') return 3.2 end
S[23]=function() modifier_Branson_Passive.PullBack(s()) return .8 end
S[24]=function() go() press(20,0) return .4 end
S[25]=function() ok(s().twirl~=nil,'the file is silent: a press starts it') return 3.4 end
S[26]=function() ok(s().twirl==nil and s().shield~=nil,'held for ever: thrown by itself') end

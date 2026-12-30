-- Q has one amount of damage: tapped, held 1.2 s, held to the end. E stands in the spin and in the slam, F (7.5 m) only in the slam
T.n,T.qd=T.n or 1,T.qd or 0
local function told(up) T.n=T.n+1 modifier_Branson_Passive.Told(tostring(T.b),T.n,0,false,0,T.qd,up and T.qd or T.qd-1) end
local function press() nAbility.RequestAbility(Q,T.b,kObjIDNone,at(3,0),5,0,nAbilitySlot.Q,kObjIDNone,true,false,nil) end
local function begin() modifier_Branson_Passive.WipeShield(s()) put(T.b,0,0) put(T.e,4,0) put(T.f,7.5,0) s().charge=T.full or 0 full(T.e) full(T.f) nAbility.SetCooldownRemaining(T.b,0,Q) T.h,T.k=hp(T.e),hp(T.f) T.qd=T.qd+1 told() press() end
local function release() T.hits=s().twirl and s().twirl.hits or -1 told(true) press() end
local function took(what) T.a,T.z=T.h-hp(T.e),T.k-hp(T.f) p('%s: %d hits, E took %.0f, F (slam only) %.0f',what,T.hits,T.a,T.z) end
S[1]=function() modifier_Branson_Passive.Told(tostring(T.b),1,0,false,0,0,0) return .1 end
S[2]=function() begin() return .1 end
S[3]=function() release() return .8 end
S[4]=function() took('tapped') T.all,T.slam=T.a,T.z ok(T.hits==0 and T.all>50 and T.slam>50,'a tap: the slam deals all of it') begin() return 1.2 end
S[5]=function() release() return .8 end
S[6]=function() took('1.2 s') ok(T.hits==2,'two hits') ok(near(T.a/T.all,1,.03),'spin + slam = %.0f%% of a tap',100*T.a/T.all) ok(near(T.z/T.slam,.733,.02),'the slam alone %.0f%% (73%%)',100*T.z/T.slam) begin() return 1 end
S[7]=function() told() return 1 end
S[8]=function() told() return 1.08 end
S[9]=function() release() return .8 end
S[10]=function() took('to the end') ok(T.hits==6,'six hits') ok(near(T.a/T.all,1,.03),'spin + slam = %.0f%% of a tap',100*T.a/T.all) ok(near(T.z/T.slam,.2,.02),'the slam alone %.0f%% (20%%)',100*T.z/T.slam) T.full=100 begin() return .1 end
S[11]=function() release() return .8 end
S[12]=function() took('tapped, 100 charge') ok(near(T.a/T.all,1.4,.05),'full charge: %.0f%%',100*T.a/T.all) end

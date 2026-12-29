-- a tap on W slows or silences right in front of him, 3 times the charge while W is held, W and R while he is silenced, who walks into the taunt, the heal in R
local function has(id,n) local m=nModifier.GetFirstModifierByGUID(id,G(n)) return m~=nil and m~=kObjIDNone end
local SL,SI='modifier_Branson_Slow','modifier_Branson_Silence'
local function run(id) return nAttribute.GetDerivedAttributeValue(id,nDerivedAttributeType.Movespeed) end
local function quiet(on) if on then T.q=nAttribute.AddAttributeModifier(T.b,AT.Silence,1,nAttributeOp.kAdd) else nAttribute.RemoveAttributeModifier(T.b,T.q) end end
local function face(x,y) nLocomotion.TeleportToPositionAndFacing(T.b,at(0,0),nVector.create(x,y,0)) end
local function taunted(id) return has(id,'modifier_Branson_Taunt') end
S[1]=function() put(T.f,0,3.5) put(T.e,3.5,0) full(T.f) full(T.b) face(0,1) s().charge=0 T.v=run(T.f) T.h=hp(T.f) cast(W) return .1 end
S[2]=function() cast(W) return .2 end
S[3]=function() ok(s().held==2 and has(T.f,SI) and not has(T.f,SL),'to Sanctum: silences in front') ok(not has(T.e,SI),'not at his side') ok(hp(T.f)>=T.h-1,'no damage') cast(W) return .1 end
S[4]=function() cast(W) return .25 end
S[5]=function() ok(s().held==1 and not has(T.f,SL),'back at once: the same enemy is spared') ok(not has(T.f,SI),'the silence is over after 0.5 s') s().fronted={} s().charge=100 s().held=2 cast(W) return .1 end
S[6]=function() cast(W) return .2 end
S[7]=function() ok(s().held==1 and has(T.f,SL),'to Sentinel: slows') ok(near(run(T.f),110+T.v*.5/2,3),'by 50%% at 100 charge: %.0f to %.0f (the game halves what goes below 220)',T.v,run(T.f)) return 1.5 end
S[8]=function() ok(not has(T.f,SL),'gone after 1.5 s') put(T.f,0,30) put(T.e,30,0) return .1 end
S[9]=function() s().charge=0 full(T.b) hurt(T.b,T.e,50,'IsPhysicalDamage') T.x=s().charge s().charge=0 cast(W) return .5 end
S[10]=function() hurt(T.b,T.e,50,'IsPhysicalDamage') ok(s().bulwark~=nil and near(s().charge/T.x,3,.05),'50 damage: %.1f charge, while held %.1f',T.x,s().charge) s().charge=0 hurt(T.b,T.e,50,'IsMagicalDamage') ok(s().charge==0,'the other type: none') quiet(true) cast(W) return .1 end
S[11]=function() ok(s().bulwark==nil,'silenced while holding: letting go still ends it') cast(W) return .5 end
S[12]=function() ok(s().bulwark==nil,'silenced: holding does not start it') cast(W) return .1 end
S[13]=function() s().charge=100 cast(R) return .3 end
S[14]=function() ok(s().spin==nil,'silenced: no spin') cast(R) quiet(false) return .2 end
S[15]=function() cast(R) return .5 end
S[16]=function() ok(s().spin~=nil,'spinning') quiet(true) cast(R) return .8 end
S[17]=function() ok(s().spin==nil and s().charge==0,'silenced in the spin: letting go still blasts') quiet(false) end
S[18]=function() s().immune={} full(T.b) put(T.b,0,0) put(T.e,30,0) put(T.f,0,30) cast(W) return .6 end
S[19]=function() ok(s().bulwark~=nil and not taunted(T.f),'holding, nobody near') put(T.f,0,5) return .3 end
S[20]=function() ok(taunted(T.f),'who comes in while he holds is taunted') cast(W) return .3 end
S[21]=function() ok(not taunted(T.f),'letting go frees him') s().charge=100 full(T.b) hurt(T.b,T.e,nGameObject.GetMaxHitPoints(T.b)*.6,'IsTrueDamage') put(T.f,0,60) put(T.e,60,0) return .2 end
S[22]=function() T.h=hp(T.b) cast(R) return 2 end
S[23]=function() T.x=hp(T.b)-T.h ok(T.x<25,'nobody in the spin: no heal (%.0f)',T.x) put(T.e,8,0) T.h=hp(T.b) T.c0=s().charge T.m=nGameObject.GetMaxHitPoints(T.b)-T.h return 3 end
S[24]=function() local want=T.m*(1-math.exp(-.4*(T.c0-s().charge)/100)) p('spent %.0f charge at %.0f missing Health: healed %.0f, on paper %.0f before what E hit',T.c0-s().charge,T.m,hp(T.b)-T.h,want) ok(hp(T.b)-T.h>want*.5,'an enemy in it: heals') end

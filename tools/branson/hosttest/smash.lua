-- a swap loads a shot for who hits him next with that damage type, 3 times the charge while W is held, W and R while he is silenced, who walks into the taunt, the heal in R
local function has(id,n) local m=nModifier.GetFirstModifierByGUID(id,G(n)) return m~=nil and m~=kObjIDNone end
local SL,SI='modifier_Branson_Slow','modifier_Branson_Silence'
local function run(id) return nAttribute.GetDerivedAttributeValue(id,nDerivedAttributeType.Movespeed) end
local function quiet(on) if on then T.q=nAttribute.AddAttributeModifier(T.b,AT.Silence,1,nAttributeOp.kAdd) else nAttribute.RemoveAttributeModifier(T.b,T.q) end end
local function face(x,y) nLocomotion.TeleportToPositionAndFacing(T.b,at(0,0),nVector.create(x,y,0)) end
local function taunted(id) return has(id,'modifier_Branson_Taunt') end
S[1]=function() put(T.b,0,0) put(T.f,0,4) put(T.e,60,0) full(T.f) full(T.b) s().charge=0 s().loaded=nil T.v=run(T.f) hurt(T.b,T.f,5,'IsPhysicalDamage') return .4 end
S[2]=function() ok(not has(T.f,SL),'no swap yet: nothing') cast(W) return .1 end
S[3]=function() cast(W) return .2 end
S[4]=function() ok(s().held==2 and s().loaded~=nil,'swapped to Sanctum: loaded') hurt(T.b,T.f,5,'IsPhysicalDamage') return .4 end
S[5]=function() ok(s().loaded~=nil and not has(T.f,SI) and not has(T.f,SL),'physical damage does not set Sanctum off') s().charge=0 hurt(T.b,T.e,5,'IsMagicalDamage') ok(s().loaded==nil and not has(T.e,SI),'magic from 60 m away does; the shot is on its way') return .35 end
S[6]=function() ok(not has(T.e,SI),'still flying after 0.35 s') return .65 end
S[7]=function() ok(has(T.e,SI) and val(T.e,'Silence')>0,'then he is silenced') hurt(T.b,T.e,5,'IsMagicalDamage') return 1.3 end
S[8]=function() ok(not has(T.e,SI),'one shot for each swap: the second hit gets nothing') cast(W) return .1 end
S[9]=function() if not T.z then T.z=1 cast(W) T.step=8 return .25 end if T.z==1 then T.z=2 ok(s().held==1 and s().loaded~=nil,'back to Sentinel: loaded') s().charge=100 hurt(T.b,T.f,5,'IsPhysicalDamage') T.step=8 return .3 end if T.z==2 then T.z=3 ok(has(T.f,SL) and near(run(T.f),110+T.v*.5/2,3),'who hits him with physical damage is slowed by 50%% at 100 charge: %.0f to %.0f (the game halves what goes below 220)',T.v,run(T.f)) end s().charge=0 full(T.b) hurt(T.b,T.e,50,'IsPhysicalDamage') T.x=s().charge s().charge=0 cast(W) return .5 end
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
S[23]=function() T.x=hp(T.b)-T.h ok(T.x>25,'nobody near: burning charge heals all the same (%.0f)',T.x) T.d=nGameObject.GetMaxHitPoints(T.b) return .5 end
S[24]=function() hurt(T.b,T.e,520,'IsPhysicalDamage') s().charge=60 T.h=hp(T.b) T.c0=60 return 1.1 end
S[25]=function() local r=ability_Branson_R_Spin local want=(T.c0-s().charge)*(nAbility.GetRankedValue(r.heals,s().r.rank)+r.healsHealth*nGameObject.GetMaxHitPoints(T.b)) p('burned %.0f charge: healed %.0f, on paper %.0f (max %.0f)',T.c0-s().charge,hp(T.b)-T.h,want,T.d) ok(near(hp(T.b)-T.h,want,want*.3),'as much as it says') end

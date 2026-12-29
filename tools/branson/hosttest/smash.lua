-- E's extra by held shield, 3 times the charge while W is held, and W and R while he is silenced
local function has(id,n) local m=nModifier.GetFirstModifierByGUID(id,G(n)) return m~=nil and m~=kObjIDNone end
local SL,SI='modifier_Branson_Slow','modifier_Branson_Silence'
local function run(id) return nAttribute.GetDerivedAttributeValue(id,nDerivedAttributeType.Movespeed) end
local function quiet(on) if on then T.q=nAttribute.AddAttributeModifier(T.b,AT.Silence,1,nAttributeOp.kAdd) else nAttribute.RemoveAttributeModifier(T.b,T.q) end end
S[1]=function() put(T.b,0,0) put(T.f,0,3) put(T.e,30,0) full(T.f) full(T.b) nLocomotion.TeleportToPositionAndFacing(T.b,at(0,0),nVector.create(0,1,0)) T.v=run(T.f) cast(E) return .6 end
S[2]=function() ok(s().held==1 and has(T.f,SL) and not has(T.f,SI),'Sentinel: the smash slows') ok(near(run(T.f)/T.v,.6,.02),'by 40%%: %.0f to %.0f',T.v,run(T.f)) return 1.5 end
S[3]=function() ok(not has(T.f,SL) and near(run(T.f),T.v,1),'gone after 1.5 s') cast(W) return .1 end
S[4]=function() cast(W) return .2 end
S[5]=function() ok(s().held==2,'swapped') nAbility.SetCooldownRemaining(T.b,0,E) cast(E) return .6 end
S[6]=function() ok(has(T.f,SI) and not has(T.f,SL) and val(T.f,'Silence')>0,'Sanctum: the smash silences') return .7 end
S[7]=function() ok(not has(T.f,SI) and val(T.f,'Silence')==0,'gone after 0.75 s') put(T.f,0,30) cast(W) return .1 end
S[8]=function() cast(W) return .2 end
S[9]=function() s().charge=0 full(T.b) hurt(T.b,T.e,50,'IsPhysicalDamage') T.x=s().charge s().charge=0 cast(W) return .5 end
S[10]=function() hurt(T.b,T.e,50,'IsPhysicalDamage') ok(s().bulwark~=nil and near(s().charge/T.x,3,.05),'50 damage: %.1f charge, while held %.1f',T.x,s().charge) s().charge=0 hurt(T.b,T.e,50,'IsMagicalDamage') ok(s().charge==0,'the other type: none') quiet(true) cast(W) return .1 end
S[11]=function() ok(s().bulwark==nil,'silenced while holding: letting go still ends it') cast(W) return .5 end
S[12]=function() ok(s().bulwark==nil,'silenced: holding does not start it') cast(W) return .1 end
S[13]=function() s().charge=100 cast(R) return .3 end
S[14]=function() ok(s().spin==nil,'silenced: no spin') cast(R) quiet(false) return .2 end
S[15]=function() cast(R) return .5 end
S[16]=function() ok(s().spin~=nil,'spinning') quiet(true) cast(R) return .8 end
S[17]=function() ok(s().spin==nil and s().charge==0,'silenced in the spin: letting go still blasts') quiet(false) end

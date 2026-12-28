local TM=G'modifier_Branson_Taunt'
local function taunted(id) return nModifier.AgentHasModifierMatchingGUID(id,TM) and true or false end
S[1]=function() put(T.b,0,0) put(T.e,7,0) put(T.f,0,-7) cast(W) return .12 end
S[2]=function() ok(s().bulwark==nil,'0.12 s down: no Bulwark yet') return .4 end
S[3]=function() ok(s().bulwark~=nil,'held: Bulwark') ok(taunted(T.e) and taunted(T.f),'both taunted') T.h=hp(T.b) hurt(T.b,T.e,200,'IsPhysicalDamage') p('200 physical through Bulwark 70%%: %.1f (50.0 = 200*.3/1.2), to heal %.1f',T.h-hp(T.b),s().toHeal or -1)
  p('slow %.2f, noattack %.0f, silence E %.0f',val(T.b,'MovementSpeedPercentDecrease'),val(T.b,'AutoAttackDisabled'),val(T.e,'Silence')) T.x=hp(T.b) return .12 end
S[4]=function() ok(hp(T.b)-T.x>30,'healed %.1f (42)',hp(T.b)-T.x) T.x=hp(T.b) hurt(T.b,T.e,100,'IsMagicalDamage') p('100 magic with Sentinel: %.1f (75.2)',T.x-hp(T.b)) cast(Q,at(12,0)) cast(E) return .7 end
S[5]=function() ok(s().shield==nil,'no Q in Bulwark') p('E walked: %.1f m from him, F %.1f',gap(T.b,T.e),gap(T.b,T.f)) T.hh=hp(T.b) return .9 end
S[6]=function() p('taunted still: %s %s (1.8 s), E %.1f F %.1f, he lost %.0f',tostring(taunted(T.e)),tostring(taunted(T.f)),gap(T.b,T.e),gap(T.b,T.f),T.hh-hp(T.b)) return .9 end
S[7]=function() ok(s().bulwark==nil,'2.5 s: let go by itself') ok(not taunted(T.e),'taunt over') cast(W) return .1 end
S[8]=function() ok(s().held==1,'the late key-up does not swap') cast(W) return .5 end
S[9]=function() ok(s().bulwark~=nil and not taunted(T.e),'Bulwark again, E is still immune') cast(W) return .1 end
S[10]=function() ok(s().bulwark==nil and s().held==1,'let go: over, no swap') ok(val(T.b,'AutoAttackDisabled')==0 and val(T.b,'MovementSpeedPercentDecrease')==0,'can attack, full speed') put(T.e,6,0) put(T.f,6,6) return 4.6 end
S[11]=function() cast(W) return .5 end
S[12]=function() p('after %.1f s: taunted again %s',4.6+1.3,tostring(taunted(T.e))) stun(T.b,T.e,.6) return .2 end
S[13]=function() ok(s().bulwark==nil,'a stun breaks Bulwark') cast(W) return .1 end
S[14]=function() ok(not s().w.down,'key-up arrives while stunned') return .8 end
S[15]=function() cast(Q,at(12,0)) return .8 end
S[16]=function() cast(W) return .5 end
S[17]=function() ok(s().bulwark~=nil and s().shield~=nil,'Bulwark with a shield planted') cast(W) return .1 end
-- every tap swaps; one while a shield is away waits for it; a quick double tap is two
S[18]=function() modifier_Branson_Passive.WipeShield(s()) nAbility.SetCooldownRemaining(T.b,0,Q) T.k=s().held cast(W) return .1 end
S[19]=function() cast(W) return .12 end
S[20]=function() ok(s().held==3-T.k,'tap: swapped') cast(W) return .1 end
S[21]=function() cast(W) return .12 end
S[22]=function() cast(W) return .1 end
S[23]=function() cast(W) return .12 end
S[24]=function() ok(s().held==3-T.k,'two quick taps: swapped twice') T.k=s().held put(T.e,20,20) put(T.f,20,-20) cast(Q,at(12,0)) return .8 end
S[25]=function() cast(W) return .1 end
S[26]=function() cast(W) return .1 end
S[27]=function() ok(s().held==T.k and s().swap and s().shield~=nil,'tap while the shield is planted: waits') cast(Q) return .9 end
S[28]=function() ok(s().shield==nil and s().held==3-T.k and not s().swap,'shield back: swapped') p('the match heard W %d times',s().w.heard) end
-- the launcher's three presses: down, up, its twin; and each of them lost once
S[29]=function() T.k=s().held cast(W) return .1 end
S[30]=function() cast(W) return .03 end
S[31]=function() cast(W) return .2 end
S[32]=function() ok(s().held==3-T.k and not s().w.down,'down, up, twin: one swap') cast(W) return .03 end
S[33]=function() cast(W) return .2 end
S[34]=function() ok(s().held==T.k and not s().w.down,'the down got lost: still one swap') cast(W) return .1 end
S[35]=function() cast(W) return .2 end
S[36]=function() ok(s().held==3-T.k and not s().w.down,'the twin got lost: one swap') cast(W) return .1 end
S[37]=function() s().w.since=s().w.since-11 cast(W) return .1 end
S[38]=function() ok(s().w.down,'both ups lost: the next press is a down again') cast(W) return .03 end
S[39]=function() cast(W) return .2 end
S[40]=function() ok(s().held==T.k and not s().w.down,'and its tap swaps') end

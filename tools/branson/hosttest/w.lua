local TM=G'modifier_Branson_Taunt'
local function taunted(id) return nModifier.AgentHasModifierMatchingGUID(id,TM) and true or false end
S[1]=function() put(T.b,0,0) put(T.e,7,0) put(T.f,0,-7) cast(W) return .12 end
S[2]=function() ok(s().bulwark==nil,'0.12 s down: no Bulwark yet') return .4 end
S[3]=function() ok(s().bulwark~=nil,'held: Bulwark') ok(taunted(T.e) and taunted(T.f),'both taunted') T.h=hp(T.b) hurt(T.b,T.e,200,'IsPhysicalDamage') p('200 physical through Bulwark 70%%: %.1f (50.0 = 200*.3/1.2), to heal %.1f (0)',T.h-hp(T.b),s().toHeal or 0)
  p('slow %.2f, noattack %.0f, silence E %.0f',val(T.b,'MovementSpeedPercentDecrease'),val(T.b,'AutoAttackDisabled'),val(T.e,'Silence')) T.x=hp(T.b) return .12 end
S[4]=function() ok(hp(T.b)-T.x<10,'no heal from blocking (%.1f)',hp(T.b)-T.x) T.x=hp(T.b) hurt(T.b,T.e,100,'IsMagicalDamage') p('100 magic with Sentinel: %.1f (75.2)',T.x-hp(T.b)) cast(Q,at(12,0)) cast(E) return .7 end
S[5]=function() ok(s().shield==nil,'no Q in Bulwark') p('E walked: %.1f m from him, F %.1f',gap(T.b,T.e),gap(T.b,T.f)) T.hh=hp(T.b) return .9 end
S[6]=function() p('taunted still: %s %s (1.8 s), E %.1f F %.1f, he lost %.0f',tostring(taunted(T.e)),tostring(taunted(T.f)),gap(T.b,T.e),gap(T.b,T.f),T.hh-hp(T.b)) return .9 end
S[7]=function() ok(s().bulwark==nil,'2.5 s: let go by itself') ok(not taunted(T.e),'taunt over') ok(wleft()>2.5,'W is on cooldown: %.1f s left',wleft()) cast(W) return .1 end
S[8]=function() ok(s().held==1 and not s().w.down,'the late key-up does not swap') wready() cast(W) return .5 end
S[9]=function() ok(s().bulwark~=nil and taunted(T.e),'Bulwark again: the same enemy is taunted again at once') cast(W) return .1 end
S[10]=function() ok(s().bulwark==nil and s().held==1,'let go: over, no swap') ok(val(T.b,'AutoAttackDisabled')==0 and val(T.b,'MovementSpeedPercentDecrease')==0,'can attack, full speed') put(T.e,6,0) put(T.f,6,6) return .6 end
S[11]=function() wready() cast(W) return .5 end
S[12]=function() ok(taunted(T.e),'and again') stun(T.b,T.e,.6) return .2 end
S[13]=function() ok(s().bulwark==nil,'a stun breaks Bulwark') cast(W) return .1 end
S[14]=function() ok(not s().w.down,'the key counts as up') wready() return .8 end
S[15]=function() cast(Q,at(12,0)) return 1.25 end
S[16]=function() cast(W) return .5 end
S[17]=function() ok(s().bulwark~=nil and s().shield~=nil,'Bulwark with a shield planted') wready() cast(W) return .1 end
-- E and F far off: the basic of E silences, and then there is no Q. Every tap swaps; one while a shield is away waits for it; a quick double tap is two
S[18]=function() put(T.e,40,20) put(T.f,40,-20) wready() modifier_Branson_Passive.WipeShield(s()) nAbility.SetCooldownRemaining(T.b,0,Q) T.k=s().held cast(W) return .1 end
S[19]=function() cast(W) return .12 end
S[20]=function() ok(s().held==3-T.k,'tap: swapped') cast(W) return .1 end
S[21]=function() cast(W) return .12 end
S[22]=function() cast(W) return .1 end
S[23]=function() cast(W) return .9 end
S[24]=function() ok(s().held==3-T.k,'two quick taps: swapped twice') T.k=s().held put(T.e,20,20) put(T.f,20,-20) cast(Q,at(12,0)) return 1.25 end
S[25]=function() cast(W) return .1 end
S[26]=function() cast(W) return .1 end
S[27]=function() ok(s().held==T.k and s().swap and s().shield~=nil,'tap while the shield is planted: waits') cast(Q) return .9 end
S[28]=function() ok(s().shield==nil and s().held==3-T.k and not s().swap,'shield back: swapped') p('the match heard W %d times',s().w.heard) end
-- the key-up got lost: the hold runs out by itself, the key counts as up, and after the cooldown a tap swaps
S[29]=function() T.k=s().held cast(W) return 3.7 end
S[30]=function() ok(not s().w.down and s().bulwark==nil and wleft()>0,'a key-up got lost: the hold ran out by itself') wready() cast(W) return .1 end
S[31]=function() cast(W) return .1 end
S[32]=function() ok(s().held==3-T.k and not s().w.down,'right again: the tap swaps') end

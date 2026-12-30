S[1]=function() put(T.b,0,0) put(T.e,5,0) put(T.f,0,12) nAttribute.AddAttributeModifier(T.b,AT.PhysicalDamageReduction,200,nAttributeOp.kAdd) nAttribute.AddAttributeModifier(T.b,AT.MagicalDamageReduction,100,nAttributeOp.kAdd) s().charge=99 cast(R) return .2 end
S[2]=function() ok(s().spin==nil,'99 charge: no spin') cast(R) s().charge=100 return .1 end
S[3]=function() T.h=hp(T.e) cast(R) return .3 end
S[4]=function() ok(s().spin~=nil,'spinning') ok(near(val(T.b,'PhysicalDamageReduction'),169,.1) and near(val(T.b,'MagicalDamageReduction'),183,.1),'averaged: armor %.0f (169) mr %.0f (183)',val(T.b,'PhysicalDamageReduction'),val(T.b,'MagicalDamageReduction'))
  ok(s().stands=='spin','the spinning move is on') ok(near(val(T.b,'MovementSpeedPercentDecrease'),.15),'15%% slower while spinning: %.2f',val(T.b,'MovementSpeedPercentDecrease'))
  hurt(T.b,T.e,200,'IsPhysicalDamage') p('charge %.1f after 0.3 s and a hit (92)',s().charge) stun(T.b,T.e,2) return .5 end
S[5]=function() p('stunned while spinning: %s, still spinning %s',tostring(modifier_Branson_Passive.Stunned(T.b)),tostring(s().spin~=nil)) return 1.2 end
S[6]=function() ok(near(val(T.e,'ArmorReductionPercentDecrease'),-.14,.02) and near(s().charge,50,5),'after 2 s about half the shred, half the charge') p('after 2 s: E lost %.0f, armor %.1f mr %.1f, charge %.1f',T.h-hp(T.e),nAttribute.GetDerivedAttributeValue and val(T.e,'ArmorReductionPercentDecrease') or 0,val(T.e,'MagicResistReductionPercentDecrease'),s().charge)
  T.x=hp(T.e) hurt(T.e,T.b,100,'IsPhysicalDamage') p('100 physical on E now: %.1f (83.3 with all its armor)',T.x-hp(T.e)) full(T.e) put(T.e,15.5,0) return .1 end
S[7]=function() s().spin.began=nGameSimulator.GetGameTime() T.h=hp(T.e) T.q=s().charge cast(R) return .2 end
S[8]=function() p('facing %.2f %.2f',nGameObject.GetFacing(T.b).x,nGameObject.GetFacing(T.b).y) p('let go: E at %.1f m, charge %.1f, blast yet: %s',gap(T.b,T.e),s().charge,tostring(T.h-hp(T.e))) return .3 end
S[9]=function() ok(gap(T.b,T.e)<4.6,'hooked to %.1f m',gap(T.b,T.e)) ok(s().charge==0 and s().spin==nil,'charge gone, over') p('blast of %.0f charge took %.0f',T.q,T.h-hp(T.e)) ok(near(val(T.b,'ImmuneToStunned'),0),'no longer immune') return .3 end
S[10]=function() ability_Branson_R_Spin.needs=50 full(T.e) put(T.e,0,-15.5) s().charge=50 cast(R) return 1.7 end
S[11]=function() full(T.e) T.h=hp(T.e) return .3 end
S[12]=function() T.z={} for i=1,2 do local o=s().spin and s().spin.shields[i] T.z[i]=o and gap(o.object,T.b) or -1 end p('hooking: shields %.1f %.1f, E %.1f',T.z[1],T.z[2],gap(T.b,T.e)) return .5 end
S[13]=function() ok(s().spin==nil,'50 charge: dry after 2 s') ok(gap(T.b,T.e)<4.6,'still hooks: %.1f m',gap(T.b,T.e)) p('took %.0f since 1.7 s (no blast)',T.h-hp(T.e)) cast(R) return .1 end
S[14]=function() s().charge=80 cast(R) return .1 end
S[15]=function() ok(s().spin~=nil,'again with 80') hurt(T.b,T.e,9999,'IsTrueDamage') return .2 end
S[16]=function() ok(s().spin==nil and s().charge>35 and s().charge<41,'died in the spin: over, charge %.1f',s().charge) return 3.3 end
S[17]=function() ok(near(val(T.e,'ArmorReductionPercentDecrease'),0),'shred gone: %.2f',val(T.e,'ArmorReductionPercentDecrease')) end

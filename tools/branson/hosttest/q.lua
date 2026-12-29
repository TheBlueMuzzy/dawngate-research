S[1]=function() put(T.b,0,0) put(T.e,8,0) put(T.f,14.5,0) T.h,T.k=hp(T.e),hp(T.f) p('hp %.0f %.0f, armor E %.0f',T.h,T.k,val(T.e,'PhysicalDamageReduction')) p('cast %s',tostring(cast(Q,at(12,0)))) return .08 end
S[2]=function() ok(s().shield==nil,'windup: nothing out yet') return .95 end
S[3]=function() ok(s().shield~=nil,'thrown') return .5 end
S[4]=function() local x=s().shield ok(x and x.phase=='planted' and near(dist(pos(x.object),at(12,0)),0,.8),'planted %.1f m from the aim',x and dist(pos(x.object),at(12,0)) or -1)
  p('E took %.0f, F (2.5 m behind it) took %.0f, both hit',T.h-hp(T.e),T.k-hp(T.f)) cast(W) return .08 end
S[5]=function() cast(W) return .1 end
S[6]=function() p('can E, F be moved: %s %s, kind %s %s, immune %s',tostring(modifier_Branson_Passive.CanMove(T.e)),tostring(modifier_Branson_Passive.CanMove(T.f)),tostring(nGameObject.GetNPCType(T.e)),tostring(nGameObject.IsStructure(T.e)),tostring(val(T.e,'ImmuneToKnockback'))) ok(s().held==1,'swap is locked while planted') put(T.e,10,1.5) cast(Q) return .5 end
S[7]=function() ok(gap(T.b,T.e)<3.6,'E hooked to %.1f m',gap(T.b,T.e)) ok(near(dist(pos(T.f),at(14.5,0)),0,.6),'F behind the shield stayed (moved %.1f)',dist(pos(T.f),at(14.5,0))) ok(s().shield==nil,'shield home') local a=hp(T.e) T.h=a
  p('Q cooldown left %.1f (rank 5: 6 from the throw)',nAbility.GetCooldownRemaining(T.b,Q) or -1) ok(cast(Q,at(12,0))~=nil and true,'asked during cooldown') return .5 end
S[8]=function() ok(s().shield==nil,'cooldown holds') nAbility.SetCooldownRemaining(T.b,0,Q) put(T.e,0,8) put(T.f,6,8) return .2 end
S[9]=function() cast(Q,at(12,0)) return 1.45 end
S[10]=function() ok(s().shield and s().shield.phase=='planted','second one planted') cast(E) return .15 end
S[11]=function() p('pulling: %.1f m on',dist(pos(T.b),T.c)) return .5 end
S[12]=function() ok(near(dist(pos(T.b),at(12,0)),0,.5),'landed %.1f m from the shield',s().shield and dist(pos(T.b),s().shield.pos) or -1) ok(s().shield and s().shield.phase=='planted','shield stays after E') p('E cooldown %.1f',nAbility.GetCooldownRemaining(T.b,E) or -1) return 9.6 end
S[13]=function() ok(s().shield==nil,'timer brought it home') cast(E) return .3 end
S[14]=function() local d=dist(pos(T.b),at(12,0)) ok(d<1.2,'E without a shield does nothing (%.1f)',d) nAbility.SetCooldownRemaining(T.b,0,Q) nAbility.SetCooldownRemaining(T.b,0,E) put(T.b,0,0) return .2 end
S[15]=function() cast(Q,at(12,0)) return 1.45 end
S[16]=function() put(T.e,12.5,2) put(T.f,6,0) T.h,T.k=hp(T.e),hp(T.f) cast(E) return .7 end
S[17]=function() p('E smash took %.0f from E, %.0f from F (4.5 m away)',T.h-hp(T.e),T.k-hp(T.f)) nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,-26,0) return .15 end
S[18]=function() ok(s().shield==nil or s().shield.phase=='back','38 m away: comes back') ok(nAbility.GetCooldownRemaining(T.b,Q)>5,'and Q cools down: %.1f s',nAbility.GetCooldownRemaining(T.b,Q)) return .9 end
S[19]=function() p('F on the way: %.1f m from him',gap(T.b,T.f)) nAbility.SetCooldownRemaining(T.b,0,Q) put(T.b,0,0) return .2 end
S[20]=function() cast(Q,at(12,0)) return .08 end
S[21]=function() stun(T.b,T.e,.5) return .5 end
S[22]=function() ok(s().shield==nil,'stunned in the windup: nothing thrown, cooldown %.1f',nAbility.GetCooldownRemaining(T.b,Q) or -1) return 1.2 end
S[23]=function() put(T.e,0,14) cast(Q,at(2,0)) return 1.45 end
S[24]=function() ok(s().shield and near(dist(s().shield.pos,T.c),2.5,.7),'aimed at his feet: %.1f m',s().shield and dist(s().shield.pos,T.c) or -1) T.o=s().shield and s().shield.object hurt(T.b,T.e,9999,'IsTrueDamage') return .3 end
S[25]=function() ok(s().shield==nil and not nObjectManager.IsValidObject(T.o),'dead: shield gone') return .1 end

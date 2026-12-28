-- (E is Desecrator: his hit silences for 0.75 s, and then the match hears no W and no Q, so step 2 waits)
-- the numbers of proposal 3: W's burst, Haste and regen by charge, Q's cooldown and speed
S[1]=function() full(T.b) full(T.e) full(T.f) put(T.b,0,0) put(T.e,3,0) put(T.f,20,0) s().charge=0 T.h,T.g=hp(T.e),hp(T.f) cast(W) return .7 end
S[2]=function() ok(s().bulwark~=nil,'Bulwark is up') T.h=hp(T.e) hurt(T.b,T.e,200,'IsPhysicalDamage') p('blocked %.0f',s().bulwark and s().bulwark.blocked or -1) T.x=s().bulwark and s().bulwark.blocked or 0 cast(W) return 1.1 end
S[3]=function() local a=val(T.e,'PhysicalDamageReduction') p('burst took %.1f, on paper %.1f (Power %.0f, armor %.0f)',T.h-hp(T.e),(140+.4*val(T.b,'Power')+.25*T.x)*100/(100+a),val(T.b,'Power'),a)
  ok(T.h-hp(T.e)>50,'letting go hits E') ok(hp(T.f)>=T.g-1,'F at 20 m is not hit') ok(near(T.x,140,1),'70%% of 200 blocked') T.h=hp(T.e) cast(W) return .6 end
S[4]=function() cast(W) return .3 end
S[5]=function() ok(hp(T.e)>=T.h-1,'again within 6 s: E is not hit twice') s().charge=100 full(T.b) return .3 end
S[6]=function() local l=nGameObject.GetPlayerLevel(T.b) p('level %s, Haste %.0f',tostring(l),val(T.b,'Haste')) ok(near(val(T.b,'Haste'),math.floor(modifier_Branson_Passive.HasteAt(T.b)),1),'Haste at full charge')
  T.r=val(T.b,'HealthRegen') hurt(T.b,T.e,nGameObject.GetMaxHitPoints(T.b)/2,'IsTrueDamage') return .2 end
S[7]=function() local m=nGameObject.GetMaxHitPoints(T.b) ok(near(val(T.b,'HealthRegen')-T.r,.03*m*(1-hp(T.b)/m),1.5),'regen +%.1f per 5 s at %.0f%% Health',val(T.b,'HealthRegen')-T.r,100*hp(T.b)/m) s().charge=0 put(T.e,0,30) put(T.f,0,-30) return 1.2 end
S[8]=function() ok(near(val(T.b,'HealthRegen'),T.r,.6),'no charge, no extra regen') nAbility.SetCooldownRemaining(T.b,0,Q) T.t=now cast(Q,at(26,0)) return .3 end
S[9]=function() ok(s().shield and s().shield.phase=='out','Q is still flying after 0.3 s') p('Q cooldown %.1f, flight %.2f s',nAbility.GetCooldownRemaining(T.b,Q),s().shield.long) ok(near(nAbility.GetCooldownRemaining(T.b,Q),6,.5),'counted from the throw') return .7 end
S[10]=function() ok(s().shield.phase=='planted','planted') cast(Q) return .35 end
S[11]=function() ok(s().shield and s().shield.phase=='back','on its way back after 0.35 s, %.2f s in all',s().shield and s().shield.long or -1) return .6 end
S[12]=function() ok(s().shield==nil,'home') end

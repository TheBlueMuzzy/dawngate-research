S[1]=function() local x=s() ok(x~=nil,'state there') ok(near(nGameObject.GetMaxResourcePoints(T.b),100,.6),'bar holds %.1f',nGameObject.GetMaxResourcePoints(T.b))
  p('base armor %.1f mr %.1f, now %.1f %.1f, max hp %.0f',nAttribute.GetBaseAttributeValue(T.b,AT.PhysicalDamageReduction),nAttribute.GetBaseAttributeValue(T.b,AT.MagicalDamageReduction),val(T.b,'PhysicalDamageReduction'),val(T.b,'MagicalDamageReduction'),nGameObject.GetMaxHitPoints(T.b))
  T.a0,T.m0=val(T.b,'PhysicalDamageReduction'),val(T.b,'MagicalDamageReduction')
  nAttribute.AddAttributeModifier(T.b,AT.PhysicalDamageReduction,100,nAttributeOp.kAdd) nAttribute.AddAttributeModifier(T.b,AT.MagicalDamageReduction,60,nAttributeOp.kAdd) return .3 end
S[2]=function() ok(near(val(T.b,'PhysicalDamageReduction'),T.a0+160) and near(val(T.b,'MagicalDamageReduction'),T.m0),'Sentinel: armor +%.1f (160), mr +%.1f (0)',val(T.b,'PhysicalDamageReduction')-T.a0,val(T.b,'MagicalDamageReduction')-T.m0)
  local h=hp(T.b) hurt(T.b,T.e,100,'IsPhysicalDamage') p('100 physical took %.1f, charge %.2f (want %.2f)',h-hp(T.b),s().charge,100/(.015*nGameObject.GetMaxHitPoints(T.b))) T.q=s().charge
  hurt(T.b,T.e,100,'IsMagicalDamage') ok(s().charge==T.q,'magic with Sentinel gives none') hurt(T.b,T.e,50,'IsTrueDamage') ok(s().charge==T.q,'true damage gives none') cast(W) return .1 end
S[3]=function() cast(W) return .2 end
S[4]=function() ok(s().held==2,'tap swapped to %d',s().held) ok(near(val(T.b,'MagicalDamageReduction'),T.m0+160) and near(val(T.b,'PhysicalDamageReduction'),T.a0),'Sanctum: mr +%.1f, armor +%.1f',val(T.b,'MagicalDamageReduction')-T.m0,val(T.b,'PhysicalDamageReduction')-T.a0)
  local h=hp(T.b) hurt(T.b,T.e,100,'IsMagicalDamage') p('100 magic took %.1f, charge %.2f',h-hp(T.b),s().charge) s().charge=80 return .2 end
S[5]=function() p('80 charge: haste %.1f, bar %.1f',val(T.b,'Haste'),nGameObject.GetResourcePoints(T.b)) return 3 end
S[6]=function() ok(near(s().charge,80),'charge after 3 s %.1f',s().charge) hurt(T.b,T.e,5000,'IsTrueDamage') return .5 end
S[7]=function() ok(not nGameObject.IsAlive(T.b) and near(s().charge,40),'dead %s, charge %.1f (40)',tostring(not nGameObject.IsAlive(T.b)),s().charge) return .1 end

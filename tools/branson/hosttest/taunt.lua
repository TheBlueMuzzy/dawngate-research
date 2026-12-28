S[1]=function() put(T.b,0,0) put(T.e,7,0) put(T.f,0,-7) for _,x in ipairs{T.e,T.f} do local b=nAbility.GetAbilityGUIDFromSlot(x,nAbilitySlot.Basic,nAbilityGUIDLookupType.Current) p('basic reach %.2f',modifier_Branson_Taunt.Reach(b)) end T.h=hp(T.b) cast(W) return .5 end
for i=2,9 do S[i]=function() p('t %.2f: E %.1f m F %.1f m, he lost %.0f, charge %.1f',(i-2)*.25+.25,gap(T.b,T.e),gap(T.b,T.f),T.h-hp(T.b),s().charge) return .25 end end
S[10]=function() cast(W) ok(val(T.e,'Silence')==0,'silence off') end

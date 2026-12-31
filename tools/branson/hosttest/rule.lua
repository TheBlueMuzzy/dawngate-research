-- the 50 charge rule [M]: Q and E at rank 5 = an average area ability (225 + 56% of Power) at 50 charge, less at 0, more at 100. Measured on the Golem, before Armor / Magic Resistance
local function raw(lost,kind) local r=val(T.f,kind==1 and 'PhysicalDamageReduction' or 'MagicalDamageReduction') return lost*(100+r)/100 end
local want={[Q]={185,.45,.45},[E]={175,.45,.6}}
local function begin(g,c) full(T.f) full(T.b) put(T.b,0,0) put(T.e,60,0) put(T.f,g==Q and 12 or 4,0) nAbility.SetCooldownRemaining(T.b,0,g) s().charge=c T.kind=3-s().held T.h=hp(T.f) end
local function check(g,c,name) local w=want[g] local pow=val(T.b,'Power') local due=(w[1]+w[2]*pow)*(1+w[3]*c/100) local got=raw(T.h-hp(T.f),T.kind)
  ok(near(got,due,due*.06),'%s at %d charge: %.0f, should be %.0f (Power %.0f)',name,c,got,due,pow) end
local n=0
for _,c in ipairs({0,50,100}) do
  S[n+1]=function() begin(E,c) return .05 end
  S[n+2]=function() s().charge=c T.h=hp(T.f) cast(E) return .4 end
  S[n+3]=function() check(E,c,'E') if c==0 then ok(near(nAbility.GetCooldownRemaining(T.b,E),4,.6),'E cools down in %.1f s (4 at rank 5)',nAbility.GetCooldownRemaining(T.b,E)) end begin(Q,c) return .1 end
  S[n+4]=function() s().charge=c T.h=hp(T.f) cast(Q,at(12,0)) return .45 end
  S[n+5]=function() check(Q,c,'Q') return .4 end
  S[n+6]=function() if s().shield then modifier_Branson_Passive.PullBack(s()) end return 1.2 end
  n=n+6
end
S[n+1]=function() local l=nGameObject.GetPlayerLevel(T.b) p('level %s: Armor %.1f, Magic Resistance %.1f',tostring(l),val(T.b,'PhysicalDamageReduction'),val(T.b,'MagicalDamageReduction')) end

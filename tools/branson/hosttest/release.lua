-- release: letting R go. Two shields come straight back and hook who is in their way (12 m wide), the rest get away; the blast only reaches 8 m
-- turned = 0: Sentinel is on his right (+x), Sanctum on his left (-x). Damage: 50 charge, 100 Power, rank 3 = 280 raw, half of each type
local function go(ex,ey,fx,fy,charge) for _,h in pairs(s().shredded) do h.till=0 end put(T.b,0,0) put(T.e,ex,ey) put(T.f,fx,fy) full(T.e) full(T.f) s().charge=100 cast(R) T.want=charge return .1 end
local function free() local t=nGameSimulator.GetGameTime() s().spin.began=t s().spin.next=t+9 for _,h in pairs(s().shredded) do h.till=0 end s().charge=T.want T.h,T.k=hp(T.e),hp(T.f) cast(R) T.q=s().charge return .12 end
S[1]=function() return go(15.5,4,-12,-5,50) end
S[2]=free
S[3]=function() ok(s().spin and s().spin.shields[1].object and s().spin.shields[2].object,'both shields fly') p('on the way: E %.1f m, F %.1f m',gap(T.b,T.e),gap(T.b,T.f)) return .5 end
S[4]=function() ok(gap(T.b,T.e)<5.5,'E at the right shield is hooked: %.1f m',gap(T.b,T.e)) ok(gap(T.b,T.f)<5.5,'F in the way of the left one is hooked: %.1f m',gap(T.b,T.f)) ok(T.h-hp(T.e)>50 and T.k-hp(T.f)>50,'both blasted: %.0f, %.0f',T.h-hp(T.e),T.k-hp(T.f)) ok(s().spin==nil and s().charge==0,'over, charge gone') return go(0,12,12,8.5,50) end
S[5]=free
S[6]=function() return .5 end
S[7]=function() ok(gap(T.b,T.e)>11.5 and T.h-hp(T.e)<1,'E 12 m in front is not hooked and not blasted: %.1f m, %.0f',gap(T.b,T.e),T.h-hp(T.e)) T.i=0 T.hit=0 T.miss=0 T.bad=0 return .01 end
-- twelve times, let go at a different moment each: who is caught must be who stands within 6.75 m (6 + a body) of the line the shields really took
local spots={{14,0},{12,8},{9,12},{0,15},{-10,10},{-15,3},{16,-2},{7,-13},{-6,-14},{3,10},{-9,7},{10,-9}}
S[8]=function() T.i=T.i+1 local a=spots[T.i] return go(a[1],a[2],-a[2],a[1],50) end
S[9]=function() local r=free() s().charge=0.01 return 0 end
S[10]=function() local x=s().spin and s().spin.shields[1] if x==nil then return 0.02 end T.way={x.from.x-x.to.x,x.from.y-x.to.y} T.mid=pos(T.b) return .5 end
S[11]=function() local w=math.sqrt(T.way[1]^2+T.way[2]^2)
  for k,o in ipairs{T.e,T.f} do local a=spots[T.i] local x,y=a[1],a[2] if k==2 then x,y=-a[2],a[1] end
    local off=math.abs(x*T.way[2]-y*T.way[1])/w local caught=gap(T.b,o)<5 if caught then T.hit=T.hit+1 else T.miss=T.miss+1 end
    if math.abs(off-6.75)>.3 and caught~=(off<6.75) then T.bad=T.bad+1 p('WRONG spot %.0f %.0f: %.1f m beside the line, caught %s',x,y,off,tostring(caught)) end end
  if T.i<12 then T.step=7 return .01 end
  ok(T.bad==0 and T.hit>5 and T.miss>5,'24 enemies on the 15 m circle: %d caught, %d got away, all as they stood',T.hit,T.miss) return go(0,7,0,-9,50) end
S[12]=free
S[13]=function() return .5 end
S[14]=function() ok(T.h-hp(T.e)>50,'E 7 m away: the blast hits, hooked or not: %.0f',T.h-hp(T.e)) ok(T.k-hp(T.f)<1,'F 9 m behind: nothing') T.tok=nAttribute.AddAttributeModifier(T.b,AT.Power,100,nAttributeOp.kAdd) return go(0,5,0,40,50) end
S[15]=function() p('power %.0f',val(T.b,'Power')) return free() end
S[16]=function() return .5 end
S[17]=function() local a,m=val(T.e,'PhysicalDamageReduction'),val(T.e,'MagicalDamageReduction') local raw=T.q*4.4+60 local want=raw/2*(100/(100+a)+100/(100+m)) T.at=0
  ok(near(T.h-hp(T.e),want,6),'%.1f charge, 100 Power: raw %.0f, half each, against %.0f / %.0f = %.0f; took %.0f',T.q,raw,a,m,want,T.h-hp(T.e)) return go(0,5,0,40,5) end
S[18]=free
S[19]=function() return .5 end
S[20]=function() p('5 charge, 100 Power (raw 82): took %.0f',T.h-hp(T.e)) end

-- charge: no charge while he spins, all of it spent when he lets go
local function st() return branson[tostring(T.b)] end
S[1]=function() put(T.b,0,0) put(T.e,5,0) put(T.f,60,0) st().charge=100 cast(R) return .8 end
S[2]=function() T.x=st().charge ok(st().spin~=nil and T.x<100,'spinning, charge %.0f',T.x) hurt(T.b,T.e,150,'IsPhysicalDamage') ok(st().charge<=T.x,'a hit while he spins gives no charge (%.0f)',st().charge) T.h=hp(T.e) cast(R) return .8 end
S[3]=function() ok(st().spin==nil and st().charge<1,'let go: all charge spent at once (%.0f left), the blast hit for %.0f',st().charge,T.h-hp(T.e)) hurt(T.b,T.e,100,'IsPhysicalDamage') ok(st().charge>0,'after it a hit gives charge again (%.0f)',st().charge) end

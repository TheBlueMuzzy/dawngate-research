-- W and R told by the launcher's file (M.Told): every tap counts, the chat doesn't, a hold lasts as long as it is held
local n,taps,ups=1,0,0
local function told(hold) n=n+1 modifier_Branson_Passive.Told(tostring(T.b),n,taps,hold or false,ups) end
local function tap() taps=taps+1 told() end
local function heard(k) modifier_Branson_Passive.Key(s(),k or 'w',1) end
S[1]=function() put(T.b,0,0) put(T.e,30,0) put(T.f,30,4) T.n0=1 modifier_Branson_Passive.Told(tostring(T.b),1,0,false,0) told() ok(s().keys~=nil,'the file is heard') return .1 end
S[2]=function() n,taps=2,0 T.h=s().held tap() return .2 end
S[3]=function() ok(s().held==T.h,'a tap the game heard nothing of (chat): no swap') return .6 end
S[4]=function() n,taps=3,1 heard() ok(s().held==T.h,'the press alone does not swap') tap() ok(s().held~=T.h,'the tap swaps at once') n=4 for i=1,6 do tap() end T.x=s().held return .1 end
S[5]=function() ok(s().held~=T.h,'six more taps on one heard press: all count') n,taps=10,8 heard() T.h=s().held tap() ok(s().held~=T.h,'and one more') return .1 end
S[6]=function() n,taps=11,9 heard() told(true) return .15 end
S[7]=function() ok(s().bulwark~=nil,'held: Bulwark') n,taps=12,9 T.h=s().held told(false) ok(s().bulwark==nil and s().held==T.h,'let go: over, no swap') return .1 end
S[8]=function() n,taps=13,9 s().charge=100 heard('r') return .5 end
S[9]=function() ok(s().spin~=nil,'R: spinning') n,taps,ups=14,9,1 told() return .1 end
S[10]=function() ok(s().spin==nil or s().spin.ending~=nil,'R let go: ends') return 1.5 end
S[11]=function() s().charge=100 n,taps,ups=15,9,2 told() heard('r') ok(s().spin~=nil,'a short R whose end came first: spins') return .4 end
S[12]=function() ok(s().spin==nil or s().spin.ending~=nil,'and still ends') return 3.5 end
S[13]=function() T.h=s().held heard() heard() return .2 end
S[14]=function() ok(s().held~=T.h,'the file fell silent: the old way works') end

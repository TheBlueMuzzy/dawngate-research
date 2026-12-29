#!/bin/bash
# bash rkey.sh: R by real key: held, a short press, then W taps after it; and W typed in the chat
cd /c/Games/Branson-Test
q() { bash ask.sh "$1"; }
q 'spins=0 spinT=0 local st=modifier_Branson_Passive.Step modifier_Branson_Passive.Step=function(s,t) st(s,t) local on=s.spin~=nil and s.spin.ending==nil if on and not wasS then spins=spins+1 end if on then spinT=spinT+.05 end wasS=on if b0h~=s.held then b0h=s.held sw=(sw or 0)+1 end end return "ok"'
r() { q 'spins=0 spinT=0 b.charge=100 return "0"' >/dev/null; bash d.sh - active:1 $2; sleep 1.2; echo "$1: $(q 'return string.format("%d spins, %.1f s, charge left %.0f, R down %s, spinning %s",spins,spinT,b.charge,tostring(b.r.down),tostring(b.spin~=nil))')"; }
r "R held 2 s" "down:R hold:R wait:2000 up:R let:R wait:300"
r "R short press" "down:R hold:R wait:60 up:R let:R wait:300"
r "R held 1 s again" "down:R hold:R wait:1000 up:R let:R wait:300"
q 'sw=0 return "0"' >/dev/null; bash d.sh - active:1 $(for i in 1 2 3 4 5 6 7; do echo down:W hold:W wait:50 up:W let:W wait:120; done); sleep .8; echo "7 taps after it: $(q 'return sw')"

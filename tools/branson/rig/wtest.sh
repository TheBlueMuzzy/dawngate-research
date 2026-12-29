#!/bin/bash
# bash wtest.sh: W with real key messages in the running test match: taps while standing, walking and attacking, then holds. Counts swaps
cd /c/Games/Branson-Test
q() { bash ask.sh "$1"; }
q 'swapsN=swapsN or 0 if not oldShow then oldShow=nEffect.CreateEffect end lastHeld=b.held if not hooked1 then hooked1=true local st=modifier_Branson_Passive.Step modifier_Branson_Passive.Step=function(s,t) st(s,t) if s.held~=lastHeld then swapsN=swapsN+1 lastHeld=s.held end if s.bulwark and not wasB then bulN=(bulN or 0)+1 end wasB=s.bulwark~=nil end end return "ready"'
tap() { echo "down:W hold:W wait:$1 up:W let:W wait:$2"; }
run() { q 'swapsN=0 bulN=0 return "0"' >/dev/null; bash d.sh - active:1 $2; sleep .8; echo "$1: $(q 'return string.format("%d swaps, %d Bulwarks, W down %s, heard %d, Bulwark now %s",swapsN,bulN,tostring(b.w.down),b.w.heard,tostring(b.bulwark~=nil))')"; }
run "6 calm taps" "$(for i in 1 2 3 4 5 6; do tap 80 700; done)"
run "8 fast taps" "$(for i in 1 2 3 4 5 6 7 8; do tap 50 130; done)"
run "6 taps while walking and clicking" "$(for i in 1 2 3 4 5 6; do echo rclick:0.6,0.4; tap 80 250; echo rclick:0.4,0.6 wait:150; done)"
run "hold 1.2 s" "down:W hold:W wait:1200 up:W let:W wait:300"
run "hold 4 s (runs out at 2.5)" "down:W hold:W wait:450 repeat:W wait:35 repeat:W wait:35 repeat:W wait:3480 up:W let:W wait:300"
run "tap after it" "$(tap 80 400)"

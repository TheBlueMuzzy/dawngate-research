#!/bin/bash
# bash spam.sh: W hammered with real key messages, at three speeds, and holds in between. Every tap must count, no Bulwark by itself
cd /c/Games/Branson-Test; rm -f out/mon/r_*.png
grep -a "branson_keys" "$APPDATA/DawngateDataq/Application.log" | tail -2 | cut -c1-200; cat keys.lua | cut -c1-260; grep -a "keys.lua at" $(ls -t Dawngate-Data/logs/hosts/*/dgsim.log | head -1) | tail -3 | cut -c1-140
q() { bash ask.sh "$1"; }
q 'swapsN=0 bulN=0 lastHeld=b.held local st=modifier_Branson_Passive.Step modifier_Branson_Passive.Step=function(s,t) st(s,t) if s.bulwark and not wasB then bulN=bulN+1 end wasB=s.bulwark~=nil end local sh=0 wPresses=0 local ky=modifier_Branson_Passive.Key modifier_Branson_Passive.Key=function(s,n,r) wPresses=wPresses+1 return ky(s,n,r) end local td=modifier_Branson_Passive.Told modifier_Branson_Passive.Told=function(...) local was=b.held td(...) if b.held~=was then swapsN=swapsN+1 end end return "id "..tostring(b.id).." keys "..tostring(b.keys and b.keys.n)'
tap() { echo "down:W hold:W wait:$1 up:W let:W wait:$2"; }
many() { for i in $(seq $1); do tap $2 $3; done; }
run() { q 'swapsN=0 bulN=0 wPresses=0 return "0"' >/dev/null; bash d.sh - active:1 $2; sleep .8; echo "$1: $(q 'return string.format("%d swaps, %d Bulwarks, the game passed on %d presses, taps told %d",swapsN,bulN,wPresses,b.keys and b.keys.taps or -1)')"; }
run "10 calm taps" "$(many 10 80 400)"
run "20 fast taps (5.5 a second)" "$(many 20 50 130)"
run "20 very fast taps (8 a second)" "$(many 20 45 80)"
bash d.sh - active:1 "down:W" "up:W" wait:100; run "20 as fast as a hand can (11 a second)" "$(many 20 35 55)"
run "hold 1 s, 5 fast taps, hold 1 s" "down:W hold:W wait:1000 up:W let:W wait:150 $(many 5 50 130) down:W hold:W wait:1000 up:W let:W wait:200"

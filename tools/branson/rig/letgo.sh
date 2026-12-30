#!/bin/bash
# bash letgo2.sh: the shields' way home 60 times slower; then the blast kept on the screen next to the spin's ring
cd /c/Games/Branson-Test; rm -f out/mon/l_*.png
bash ask.sh "b.held=1 b.charge=100 ability_Branson_Q_Slam.returnSpeed=1.5 ability_Branson_R_Spin.hookTime=9.5 return 1" >/dev/null; sleep .4
(bash d.sh - active:1 move:0.8,0.5 down:R hold:R wait:900 up:R let:R) & sleep 1.6; for i in 1 2 3 4 5; do bash d.sh l_h$i >/dev/null; done; wait
bash ask.sh "return string.format('%s %s',tostring(b.spin and #b.spin.shields),tostring(b.spin and b.spin.shields[1] and b.spin.shields[1].links))"
sleep 2; bash ask.sh "ability_Branson_Q_Slam.returnSpeed=90 ability_Branson_R_Spin.hookTime=.25 return 1" >/dev/null
printf 'local b for _,x in pairs(branson or {}) do b=x end local t=nGameSimulator.GetGameTime() if t-(blast_at or 0)>.2 then blast_at=t nEffect.CreateEffect(false,nUtil.GetAsset("branson_blast.ServerEventDef"),kObjIDNone,nGameObject.GetPosition(b.id),kZeroVector,b.id,b.team,0,kObjIDNone,kZeroVector,0) end return ""' > cheat.new; mv cheat.new cheat.lua; sleep 1; bash d.sh l_b1 >/dev/null; bash d.sh l_b2 >/dev/null
bash ask.sh "b.charge=0 return 'off'"

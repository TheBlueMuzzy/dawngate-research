#!/bin/bash
# bash float.sh: 12 throws down, both shields, a picture of each: does it stand in its slot every time?
cd /c/Games/Branson-Test; rm -f out/mon/f_*.png
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$((i%2+1)) nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 1" >/dev/null
bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(0,-1,0),9,5) return 1" >/dev/null; sleep .9; bash d.sh f_$i >/dev/null; done
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/fsheet.png $(for i in 1 2 3 4 5 6 7 8 9 10 11 12; do echo f_$i,.5,.58,.14; done)

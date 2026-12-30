#!/bin/bash
# bash spinsnap.sh: the chain from the drum over his hand to the shield: R by real key, Q held with each shield, standing and running
cd /c/Games/Branson-Test; rm -f out/mon/v_*.png
home() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 b.charge=100 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,-.3,0)) return 1" >/dev/null; sleep .4; }
home 1; (bash d.sh - active:1 move:0.8,0.5 down:R hold:R wait:6500 up:R let:R) & sleep .8; for i in 1 2 3 4; do bash d.sh v_r$i >/dev/null; done; wait; sleep 1
for h in 1 2; do home $h; (bash d.sh - active:1 move:0.8,0.5 wait:100 down:Q hold:Q wait:2700 up:Q let:Q) & sleep .75; for i in 1 2 3; do bash d.sh v_q$h$i >/dev/null; done; wait; sleep 1; done
home 1; (bash d.sh - active:1 move:0.7,0.5 rclick:0.7,0.5 wait:100 down:Q hold:Q wait:2700 up:Q let:Q) & sleep .75; for i in 1 2; do bash d.sh v_m$i >/dev/null; done; wait
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/vsheet.png v_r1,.5,.45,.3 v_r2,.5,.45,.3 v_r3,.5,.45,.3 v_r4,.5,.45,.3 v_q11,.5,.45,.24 v_q12,.5,.45,.24 v_q13,.5,.45,.24 v_q21,.5,.45,.24 v_q22,.5,.45,.24 v_q23,.5,.45,.24 v_m1,.5,.45,.3 v_m2,.5,.45,.3

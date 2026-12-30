#!/bin/bash
# bash packsnap.sh: where does the chain leave his pack? Standing: 4 throws with each shield held; running: shield behind, beside, in front
cd /c/Games/Branson-Test; rm -f out/mon/p_*.png
home() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create($2,$3,0)) return 1" >/dev/null; sleep .3; }
throw() { bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create($1,$2,0),$3,5) return 1" >/dev/null; sleep .9; }
SIDE="local x=b.shield return 'held '..b.held..' end '..tostring(x and x.drum)"
for h in 1 2; do for d in "1 0" "0 -1" "-1 0" "0 1"; do set -- $d; home $h $1 $2; throw $1 $2 10; n=p_s${h}_$1_$2; bash d.sh $n >/dev/null; done; bash ask.sh "$SIDE"; done
# he looks up, the shield lies to the right
home 1 0 1; throw 1 0 10; bash d.sh p_side1 >/dev/null; home 2 0 1; throw 1 0 10; bash d.sh p_side2 >/dev/null
# running to the left, the shield at the right, below, at the left
i=0; for d in "1 0" "0 -1" "-1 0"; do set -- $d; i=$((i+1)); home $((i%2+1)) $1 $2; throw $1 $2 10; (bash d.sh - active:1 rclick:0.3,0.45 wait:100 >/dev/null) ; sleep .25; bash d.sh p_run$i >/dev/null; bash ask.sh "$SIDE"; done
P="/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe"; "$P" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/psheet.png p_s1_1_0,.54,.42,.24 p_s1_0_-1,.5,.45,.24 p_s1_-1_0,.46,.42,.24 p_s1_0_1,.5,.36,.24 p_s2_1_0,.54,.42,.24 p_s2_0_-1,.5,.45,.24 p_s2_-1_0,.46,.42,.24 p_s2_0_1,.5,.36,.24 p_side1,.54,.42,.24 p_side2,.54,.42,.24 p_run1,.5,.42,.3 p_run2,.5,.45,.3 p_run3,.46,.42,.3

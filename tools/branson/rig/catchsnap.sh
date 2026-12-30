#!/bin/bash
# SLOW=1 with slowcatch.js, then bash catchsnap.sh: the arm that reaches for the shield and takes it, slowed down, from four sides and in both stances
cd /c/Games/Branson-Test; rm -f out/mon/c_*.png; Q=ability_Branson_Q_Slam
bash ask.sh "$Q.planted=90 $Q.returnSpeed,$Q.shrinking=2.5,2 return 1" >/dev/null
SAY="local x=b.shield return x and (x.phase..(x.home and ' home' or '')..' reach '..tostring(x.reached)) or 'gone'"
one() { # name held shield-direction: he faces down the screen
  bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$2 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(0,-1,0)) return 1" >/dev/null; sleep .5
  bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create($3,0),9,5) return 1" >/dev/null; sleep 1.1
  bash ask.sh "modifier_Branson_Passive.PullBack(b) return 1" >/dev/null; sleep .9
  bash d.sh c_$1a >/dev/null; echo "$1: $(bash ask.sh "$SAY")"; sleep ${4:-1.6}; bash d.sh c_$1b >/dev/null; sleep .9; bash d.sh c_$1c >/dev/null; sleep .8; }
one front2 2 0,-1; one side2 2 -1,0; one back2 2 0,1; one across2 2 .77,-.64; one front1 1 0,-1; one side1 1 1,0
bash ask.sh "$Q.planted,$Q.returnSpeed,$Q.shrinking=10,90,.15 return 1" >/dev/null
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/csheet.png $(for n in front2 side2 back2 across2 front1 side1; do for s in a b c; do echo "c_$n$s,.5,.45,.2"; done; done)
# E, slowed down: his hand on the chain, and how it ends
E=ability_Branson_E_Pull; was=$(bash ask.sh "return $E.speed" | grep -oE "[0-9.]+$")
bash ask.sh "$Q.planted=90 $E.speed=4 return 1" >/dev/null
for h in 1 2; do bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$h local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(0,-1,0)) return 1" >/dev/null; sleep .5
bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(.8,-.6,0),14,5) return 1" >/dev/null; sleep 1
bash ask.sh "local I=nUtil.SPID('ability_Branson_E_Pull') nAbility.SetCooldownRemaining(b.id,0,I) return tostring(nAbility.RequestAbility(I,b.id,kObjIDNone,b.shield.pos,5,0,nAbilitySlot.E,kObjIDNone,true,false,nil))"; sleep .6
bash d.sh c_e${h}a >/dev/null; for k in b c d; do bash d.sh c_e$h$k >/dev/null; done; sleep 1; done
bash ask.sh "$Q.planted=10 $E.speed=$was return 1" >/dev/null
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/esheet.png $(for h in 1 2; do for s in a b c d; do echo "c_e$h$s,.5,.45,.25"; done; done)

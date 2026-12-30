#!/bin/bash
# bash chainoff.sh: the shield stands off his screen, above or below: is the chain still there?
cd /c/Games/Branson-Test; rm -f out/mon/f_*.png
bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=1 local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 1" >/dev/null
bash ask.sh "ability_Branson_Q_Slam.stuck=90 ability_Branson_Q_Slam.chain=300 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) modifier_Branson_Passive.Throw(b,nVector.create(1,0,0),10,5) return 1" >/dev/null; sleep .8
for d in 16 31 34; do bash ask.sh "local x=b.shield local n=nVector.create(x.pos.x,x.pos.y+($d),nGameObject.GetPosition(b.id).z) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 1" >/dev/null; sleep .7; bash d.sh f_$d >/dev/null; bash ask.sh "local x=b.shield local a,c=nGameObject.GetPosition(b.id),x and x.pos return '$d m: dx '..string.format('%.1f dy %.1f',a.x-c.x,a.y-c.y)..' links '..tostring(x and x.links)..' phase '..tostring(x and x.phase)"; done
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/fsheet2.png $(for d in 16 31 34; do echo f_$d,.5,.5,1; done)

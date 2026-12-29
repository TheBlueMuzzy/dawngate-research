#!/bin/bash
# bash shot.sh: pictures of the loaded shield: unloaded, loaded, the shot flying (made slow), both shields
cd /c/Games/Branson-Test; rm -f out/mon/r_*.png
P="for _,f in pairs(foes or {}) do pcall(nObjectManager.RemoveObjectById,f) end foes={} b.charge=100 b.loaded=nil local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,-.6,0)) local g,o=nLocomotion.GetClosestPosition(b.id,nVector.create(n.x+13,n.y-3,n.z)) foes[1]=nObjectManager.CreateObject(nUtil.GetAsset('desecrator.Noun'),2,o,kIdentityQuaternion,1)"
for k in 1 2; do bash ask.sh "ability_Branson_W_Shields.shotSpeed=3 ability_Branson_W_Shields.shotGains=0 $P b.held=$k return 'ok'"; sleep 2; bash d.sh r_${k}a
bash ask.sh "b.held=$((3-k)) b.swap=true return 'swap'"; sleep 1.5; bash d.sh r_${k}b
bash ask.sh "b.setOff={who=foes[1],kind=$k} b.loaded=nil return 'shot'"; bash d.sh r_${k}c; bash d.sh r_${k}d; sleep 4; bash d.sh r_${k}e; done
bash ask.sh "ability_Branson_W_Shields.shotSpeed=70 ability_Branson_W_Shields.shotGains=20 return 'back'"
QT_QPA_PLATFORM=offscreen "/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/sheet.py C:/Games/Branson-Test/out/mon/shot.png 800 500 2 r_1a r_1b r_1c r_1d r_1e r_2a r_2b r_2c r_2d r_2e; date

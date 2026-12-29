#!/bin/bash
# bash slam.sh: pictures of Q's wind-up, flight and planted shield, E's smash with each shield (slow / silence)
cd /c/Games/Branson-Test; rm -f out/mon/s_*.png
P="for _,f in pairs(foes or {}) do pcall(nObjectManager.RemoveObjectById,f) end foes={} b.shield=nil local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,-.3,0)) for i=1,2 do local g,o=nLocomotion.GetClosestPosition(b.id,nVector.create(n.x+4+i*4,n.y-1,n.z)) foes[i]=nObjectManager.CreateObject(nUtil.GetAsset('desecrator.Noun'),2,o,kIdentityQuaternion,1) end"
Q="nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local a=nGameObject.GetPosition(b.id) nAbility.RequestAbility(nUtil.SPID('ability_Branson_Q_Slam'),b.id,kObjIDNone,nVector.create(a.x+11,a.y-3,a.z),5,0,nAbilitySlot.Q,kObjIDNone,true,false,nil)"
E="nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_E_Pull')) return tostring(nAbility.RequestAbility(nUtil.SPID('ability_Branson_E_Pull'),b.id,kObjIDNone,nGameObject.GetPosition(b.id),5,0,nAbilitySlot.E,kObjIDNone,true,false,nil))"
echo "place: $(bash ask.sh "$P return 'ok'")"
go() { printf 'if slam_id=="%s" then return "" end slam_id="%s"\nlocal b for _,x in pairs(branson or {}) do b=x end\npcall(function() %s end) return "SLAM %s"' $1 $1 "$2" $1 > cheat.new; mv cheat.new cheat.lua; }
for d in 0.05 0.2 0.35 0.5 0.65 0.8; do bash ask.sh "b.shield=nil return 1" >/dev/null; sleep .4; go "q$d$RANDOM" "$Q"; sleep $d; bash d.sh s_q${d/./}; sleep .6; done
bash ask.sh "$E" ; sleep .2; bash d.sh s_smash1; sleep 1
bash ask.sh "b.shield=nil b.held=2 $P $E"; sleep .1; bash d.sh s_smash2
bash ask.sh "b.held=1 b.shield=nil return 1"
QT_QPA_PLATFORM=offscreen "/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/sheet.py C:/Games/Branson-Test/out/mon/slam.png 800 500 2 s_q005 s_q02 s_q035 s_q05 s_q065 s_q08 s_smash1 s_smash2; date

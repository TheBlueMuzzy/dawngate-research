#!/bin/bash
# bash motion.sh: the throw and the pull slowed down for the camera (in this test match only): does the shield grow, land, travel and shrink as it should? Then a real E
cd /c/Games/Branson-Test; rm -f out/mon/m_*.png
Q=ability_Branson_Q_Slam
set_() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(0,-1,0)) return 1" >/dev/null; sleep .5; }
SAY="local x=b.shield return x and (x.phase..(x.home and ' home' or '')..' size '..nGameObject.GetScale(x.object)) or 'gone'"
# a picture takes more than a second, so everything is stretched to about ten
bash ask.sh "$Q.planted=90 $Q.flight,$Q.growing=9,5 return 1" >/dev/null; set_ 2
bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(.8,-.6,0),12,5) return 1" >/dev/null
for i in 1 2 3 4 5 6 7 8 9; do bash d.sh m_out$i >/dev/null; bash ask.sh "$SAY"; done
bash ask.sh "$Q.returnSpeed,$Q.shrinking=1,6 modifier_Branson_Passive.PullBack(b) return 1" >/dev/null
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do bash d.sh m_back$i >/dev/null; bash ask.sh "$SAY"; done
bash ask.sh "$Q.planted,$Q.flight,$Q.growing,$Q.returnSpeed,$Q.shrinking=10,.3,.1,90,.15 return 1" >/dev/null
for k in 1 2; do
  set_ $k; bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(.8,-.6,0),11,5) return 1" >/dev/null; sleep 1
  bash ask.sh "local E=nUtil.SPID('ability_Branson_E_Pull') nAbility.SetCooldownRemaining(b.id,0,E) return tostring(nAbility.RequestAbility(E,b.id,kObjIDNone,b.shield.pos,5,0,nAbilitySlot.E,kObjIDNone,true,false,nil))"; sleep .6
  bash ask.sh "local a=nGameObject.GetPosition(b.id) local x=b.shield return x and ('E: he is '..math.sqrt((a.x-x.pos.x)^2+(a.y-x.pos.y)^2)..' m from the shield') or 'no shield'"
  bash d.sh m_e$k >/dev/null
done
ls out/mon/m_*.png | wc -l

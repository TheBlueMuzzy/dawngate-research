#!/bin/bash
# bash motion.sh: the throw and the pull slowed down for the camera (in this test match only): does the shield grow, land, travel and shrink as it should? Then a real E
cd /c/Games/Branson-Test; rm -f out/mon/m_*.png
Q=ability_Branson_Q_Slam
set_() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(0,-1,0)) return 1" >/dev/null; sleep .5; }
bash ask.sh "$Q.flight,$Q.growing=4,1.6 return 1" >/dev/null; set_ 2
bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(.8,-.6,0),12,5) return 1" >/dev/null
for i in 1 2 3 4 5 6 7 8; do bash d.sh m_out$i >/dev/null; done; sleep 1; bash d.sh m_land >/dev/null
bash ask.sh "$Q.returnSpeed,$Q.shrinking=3,2.5 modifier_Branson_Passive.PullBack(b) return 1" >/dev/null
for i in 1 2 3 4 5 6 7 8 9 10; do bash d.sh m_back$i >/dev/null; done
bash ask.sh "$Q.flight,$Q.growing,$Q.returnSpeed,$Q.shrinking=.3,.1,90,.15 return 1" >/dev/null
for k in 1 2; do
  set_ $k; bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create(.8,-.6,0),11,5) return 1" >/dev/null; sleep 1
  bash ask.sh "nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_E_Pull')) return 1" >/dev/null
  bash d.sh - active:1 key:E wait:700 >/dev/null
  bash ask.sh "local a=nGameObject.GetPosition(b.id) local x=b.shield return x and ('E: he is '..math.sqrt((a.x-x.pos.x)^2+(a.y-x.pos.y)^2)..' m from the shield') or 'no shield'"
  bash d.sh m_e$k >/dev/null
done
ls out/mon/m_*.png | wc -l

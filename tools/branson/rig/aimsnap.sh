#!/bin/bash
# bash aimsnap.sh: Q held by real key: the thin line grows, the game's circle goes with the cursor; then does he land in that circle?
cd /c/Games/Branson-Test; rm -f out/mon/m_*.png
home() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) ability_Branson_Q_Slam.planted=900 local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 1" >/dev/null; }
# the picture takes a while: the hold lasts longer here, and grows slowly
bash ask.sh "ability_Branson_Q_Slam.hold=60 return 1" >/dev/null
home; bash d.sh m_1 active:1 move:0.85,0.5 wait:200 down:Q hold:Q wait:300 >/dev/null; bash d.sh m_2 active:1 wait:1500 >/dev/null; bash d.sh m_3 active:1 move:0.62,0.62 wait:400 >/dev/null; bash d.sh m_4 active:1 move:0.4,0.3 wait:400 >/dev/null
bash d.sh - active:1 up:Q let:Q wait:700 >/dev/null; bash d.sh m_5 >/dev/null; bash d.sh m_6 active:1 move:0.7,0.3 wait:500 >/dev/null
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/msheet.png m_1,.5,.5,.9 m_2,.5,.5,.9 m_3,.5,.5,.9 m_4,.5,.5,.9 m_5,.5,.5,.9 m_6,.5,.5,.9
bash ask.sh "local x,a=b.shield,nGameObject.GetPosition(b.id) return x and string.format('landed %.1f %.1f from him',x.pos.x-a.x,x.pos.y-a.y) or 'no shield'"

#!/bin/bash
# bash qhold.sh: Q by real key: held short, half and long, cursor near and far, too long; what it looks like, standing and running; then the pull with the key held
cd /c/Games/Branson-Test; rm -f out/mon/h_*.png
home() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=${1:-1} nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,-.3,0)) return 'ok'" >/dev/null; sleep .4; }
where() { bash ask.sh "local x=b.shield local a=nGameObject.GetPosition(b.id) return x and string.format('%s at %.1f m (%.1f %.1f)',x.phase,math.sqrt((x.pos.x-a.x)^2+(x.pos.y-a.y)^2),x.pos.x-a.x,x.pos.y-a.y) or 'no shield, twirl '..tostring(b.twirl~=nil)"; }
bash ask.sh "if not q0 then q0=modifier_Branson_Passive.Fling modifier_Branson_Passive.Fling=function(s,p) local x=s.twirl if x then flung=string.format('after %.2f s, cursor %s',nGameSimulator.GetGameTime()-x.since,p and string.format('%.1f m',math.sqrt((p.x-nGameObject.GetPosition(s.id).x)^2+(p.y-nGameObject.GetPosition(s.id).y)^2)) or 'LOST') end return q0(s,p) end end return 'ok'"
q() { home; bash ask.sh "flung='never' return 1" >/dev/null; bash d.sh - active:1 move:$3 wait:300 down:Q hold:Q wait:$2 up:Q let:Q wait:250; echo "$1: $(where) | $(bash ask.sh 'return flung')"; sleep .5; }
q "tap" 60 0.7,0.5; q "0.75 s, far" 750 0.9,0.5; q "1.7 s, far" 1700 0.9,0.5; q "1.7 s, near" 1700 0.6,0.45; q "4 s" 4000 0.75,0.6
home 1; (bash d.sh - active:1 move:0.8,0.5 wait:200 down:Q hold:Q wait:2700 up:Q let:Q) & sleep .75; for i in 1 2 3 4; do bash d.sh h_a$i; done; wait
sleep 1; bash d.sh h_stuck active:1 move:0.444,0.925 wait:700
home 2; (bash d.sh - active:1 move:0.8,0.5 rclick:0.8,0.5 wait:100 down:Q hold:Q wait:2700 up:Q let:Q) & sleep .75; for i in 1 2 3 4; do bash d.sh h_b$i; done; wait; sleep .3; bash d.sh h_fly
sleep 1.5; bash d.sh - active:1 down:Q hold:Q wait:900 up:Q let:Q wait:300; echo "pulled with Q held 0.9 s: $(where)"
QT_QPA_PLATFORM=offscreen "/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/sheet.py C:/Games/Branson-Test/out/mon/hold.png 700 440 2 h_a1 h_a2 h_a3 h_a4 h_b1 h_b2 h_b3 h_b4 h_stuck h_fly

#!/bin/bash
# bash esnap.sh: E without a shield out, seen as it lands: the circle's middle 2 / 3.5 / 5 m in front; then the texts
cd /c/Games/Branson-Test; rm -f out/mon/e_*.png
go() { printf 'if new_id=="%s" then return "" end new_id="%s"\nlocal b for _,x in pairs(branson or {}) do b=x end\nlocal okay,err=pcall(function() %s end) return "NEW %s "..tostring(err)' $1 $1 "$2" $1 > cheat.new; mv cheat.new cheat.lua; }
for v in 2 3.5 5; do for w in "1 0 r" "0 -1 d"; do set -- $w
  bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=1 ability_Branson_E_Pull.ahead=$v local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create($1,$2,0)) return 'ok'" >/dev/null; sleep 1.2
  go "e$v$3$RANDOM" "modifier_Branson_Passive.Smash(b,5) nGameObject.SetAnimationState(b.id,modifier_Branson_Passive.SlamMove(b.id))"
  for i in 1 2 3 4; do bash d.sh e_${v/./}$3$i; done; done; done
bash ask.sh "ability_Branson_E_Pull.ahead=2 local f=nGameObject.GetFacing(b.id) return string.format('facing %.1f %.1f, max health %.0f',f.x,f.y,nGameObject.GetMaxHitPoints(b.id))"
for a in "q 0.413" "e 0.477" "r 0.509"; do set -- $a; bash d.sh e_text$1 active:1 move:$2,0.925 wait:1200; done

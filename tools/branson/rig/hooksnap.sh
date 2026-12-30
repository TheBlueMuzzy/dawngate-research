#!/bin/bash
# bash hooksnap.sh: the shield planted, the marks around the hook's box; E's smash at 4 m; then a pull with enemies in it
cd /c/Games/Branson-Test; rm -f out/mon/k_*.png
set_() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 'ok'" >/dev/null; sleep .6; }
throw() { bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create($1,$2,0),$3,5) return tostring(b.shield~=nil)"; sleep 1.6; }
set_ 1; throw 1 0 11; for i in 1 2 3; do bash d.sh k_a$i; done
set_ 2; throw .26 -.966 11; for i in 1 2 3; do bash d.sh k_b$i; done
set_ 1; bash ask.sh "modifier_Branson_Passive.Smash(b,5) return tostring(ability_Branson_E_Pull.ahead)"; bash d.sh k_e
set_ 1; bash d.sh - active:1 move:0.8,0.5 wait:200 down:Q hold:Q wait:900 >/dev/null & sleep 1.2; bash d.sh k_q; wait; bash d.sh - active:1 up:Q let:Q wait:200 >/dev/null

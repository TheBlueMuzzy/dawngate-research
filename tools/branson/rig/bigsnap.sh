#!/bin/bash
# bash bigsnap.sh: the big planted shield and its broken ground, thrown right, down, up-left, down-right; just after the pull; and E landing on it
cd /c/Games/Branson-Test; rm -f out/mon/g_*.png
set_() { bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=$1 nAbility.SetCooldownRemaining(b.id,0,nUtil.SPID('ability_Branson_Q_Slam')) local f,n=nLocomotion.GetClosestPosition(b.id,nVector.create(-89,47,0)) nLocomotion.TeleportToPositionAndFacing(b.id,n,nVector.create(1,0,0)) return 'ok'" >/dev/null; sleep .6; }
throw() { bash ask.sh "modifier_Branson_Passive.Throw(b,nVector.create($1,$2,0),$3,5) return tostring(b.shield~=nil)" >/dev/null; sleep 1.2; }
set_ 1; throw 1 0 11; bash d.sh g_right
set_ 2; throw 0 -1 9; bash d.sh g_down
set_ 1; throw .707 -.707 10; bash d.sh g_diag
set_ 2; throw -.6 .8 9; bash d.sh g_upleft
set_ 2; throw 1 0 11; bash ask.sh "modifier_Branson_Passive.PullBack(b) return 'pull'" >/dev/null; bash d.sh g_after; bash d.sh g_after2
set_ 2; throw 1 0 11; bash d.sh - active:1 key:E wait:900 >/dev/null; bash d.sh g_e

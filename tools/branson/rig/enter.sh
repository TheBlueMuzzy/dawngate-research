#!/bin/bash
# bash enter.sh: clicks Finalize until the match loads (50 s at most), closes the tips, gives level 20 and all ranks
cd /c/Games/Branson-Test; A="$APPDATA/DawngateDataq/Application.log"; in=
for i in $(seq 50); do
  grep -aq 'kGameStateDungeon$' "$A" && in=yes && break
  grep -aq 'PreDungeon -> ' "$A" || { [ $((i%4)) = 1 ] && bash d.sh - active:1 click:0.65,0.755 >/dev/null; }
  sleep 1
done
[ -z "$in" ] && echo "NOT in the match yet after $SECONDS s, run again" && exit 1
sleep 4; bash ask.sh 'nGameObject.GrantXP(0,30000,false,nXPSourceType.Cheat) return "xp"'
bash d.sh - active:1 click:0.910,0.647 wait:900 click:0.910,0.647 wait:300 $(for i in 1 2 3 4 5; do for x in 0.413 0.444 0.477 0.509; do echo "click:$x,0.886 wait:180"; done; done) >/dev/null
echo "ready after $SECONDS s"

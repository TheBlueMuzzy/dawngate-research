#!/bin/bash
# bash start.sh: newest launcher and mods, then a parked match as Branson, level 20
T=/c/Users/joebr/Documents/dev/research/dawngate/tools; cd /c/Games/Branson-Test; pid=$(cat out/pid 2>/dev/null)
g=$(grep -o 'game pid [0-9]*' out/client.txt | grep -o '[0-9]*' | tail -1); [ -n "$g" ] && tasklist //FI "PID eq $g" | grep -q Dawngate && { taskkill //F //PID $g >/dev/null; sleep 8; }
node $T/branson/make.js >/dev/null; cp -r $T/branson/mod/branson $T/beryl/mod/beryl mods/; [ -n "$PROBE" ] && cp /c/Games/Branson-Art/work/screen_probe.lua mods/branson/scripts/modifier_Branson_Screen.lua; [ -n "$SLOW" ] && node ${SLOW}.js; cp ${EXE:-/c/Games/Beryl-Dev/build/start-client.exe} Start-Client.exe || exit 1
echo 'return ""' > cheat.lua; echo > keys.lua; A="$APPDATA/DawngateDataq/Application.log"; mv "$A" "$A.old" 2>/dev/null
(bash go.sh 240 '24:0.5555,0.8514;26:0.5555,0.8514;28:0.8016,0.8486;32:0.4984,0.0833;36:0.1109,0.4722;40:0.4055,0.8236' none > /dev/null 2>&1 &)
for i in $(seq 160); do sleep 1; grep -aq 'PreDungeon$' "$A" 2>/dev/null && break; done; sleep 7
rm -f out/mon/i_preview.png; bash d.sh i_preview active:1 click:0.435,0.264 wait:3500; bash d.sh - click:0.65,0.75 wait:3000 click:0.65,0.755 wait:2000 click:0.65,0.755 wait:2000 click:0.65,0.755 >/dev/null
echo "chosen after $SECONDS s"

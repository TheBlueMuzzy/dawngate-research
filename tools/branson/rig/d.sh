#!/bin/bash
# bash d.sh <picture name> <steps...>: input, then a picture (out/mon/<name>.png)
cd /c/Games/Branson-Test; n=$1; shift; pid=$(grep -o 'game pid [0-9]*' out/client.txt | grep -o '[0-9]*' | tail -1)
[ $# -gt 0 ] && ./drive/drive.exe $pid "$@"
[ "$n" = - ] && exit; tasklist //FI "PID eq $pid" | grep -q Dawngate || { echo "the game is closed"; exit 1; }; echo -n "$n" > out/mon/shot.request; for i in $(seq 60); do sleep .25; [ -f "out/mon/$n.png" ] && break; done; ls out/mon/$n.png

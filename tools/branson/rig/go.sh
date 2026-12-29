#!/bin/bash
# bash go.sh <seconds> "<actions>" "<shot times>" [login]: a parked game through the test copy
cd /c/Games/Branson-Test; rm -f held.txt; touch held.txt; mkdir -p out
DAWNGATE_TEST_HELDKEYS=C:/Games/Branson-Test/held.txt ./Start-Client.exe --test-park --test-lane q --non-interactive --trust --launcher off > out/client.txt 2>&1 &
echo $! > out/pid
powershell -ExecutionPolicy Bypass -File C:/Games/Beryl-Dev/source/re/scripts/launch_monitor.ps1 -Attach -AttachWait 200 -Background -NoCapture -GameDir C:/Games/Branson-Test/Dawngate-Data/client/Dawngate -OutDir C:/Games/Branson-Test/out/mon -Seconds $1 -Login "${4:-$TEST_LOGIN}" -LoginAt 16 -Actions "$2" -ShotTimes "$3" > out/mon.txt 2>&1
wait

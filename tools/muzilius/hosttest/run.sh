#!/bin/bash
# bash run.sh <seconds> <test>: one test in the match engine, its lines and any error (each once)
cd "$(dirname "$0")"; PROBE=60 timeout 58 powershell -ExecutionPolicy Bypass -File run.ps1 $1 $2.lua >/dev/null; echo "== $2"
grep -a "dgsim_probe" hostrun/dgsim.log | sed 's/.*probe.lua: //' | grep -vE "^cast|^arena|^made|^passive|FAILED" | cut -c1-190
grep -aE "LUA ERROR|probe.lua FAILED" -A2 hostrun/dgsim.log | sed 's/^ *[0-9]* *\[[^]]*\]//' | sort -u | head -4 | cut -c1-240

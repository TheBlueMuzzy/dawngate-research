#!/bin/bash
# bash run.sh <seconds> <test>: one Branson test in the match engine (Beryl's runner). common.lua goes in front of the test
cd "$(dirname "$0")"; B=../../beryl/hosttest; cat common.lua $2.lua tail.lua > $B/hostrun/branson_test.lua
cd $B; PROBE=60 timeout 110 powershell -ExecutionPolicy Bypass -File run.ps1 $1 hostrun/branson_test.lua >/dev/null; echo "== $2"
grep -a "dgsim_probe" hostrun/dgsim.log | sed 's/.*probe.lua: //' | grep -v "FAILED" | cut -c1-210
grep -aE "LUA ERROR|probe.lua FAILED" -A3 hostrun/dgsim.log | sed 's/^ *[0-9]* *\[[^]]*\]//' | sort -u | head -${ERR:-8} | cut -c1-300

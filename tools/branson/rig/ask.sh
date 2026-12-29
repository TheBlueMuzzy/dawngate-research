#!/bin/bash
# bash ask.sh '<lua>': runs it once in the running match, prints what it returns
cd /c/Games/Branson-Test; id=q$RANDOM; printf 'if ask_id=="%s" then return "" end ask_id="%s"\nlocal b for _,x in pairs(branson or {}) do b=x end\nlocal ok,r=pcall(function() %s end) return "ANS %s "..tostring(r)' "$id" "$id" "$1" "$id" > cheat.new; mv cheat.new cheat.lua
L=$(ls -t Dawngate-Data/logs/hosts/*/dgsim.log | head -1); for i in $(seq 40); do sleep .25; r=$(grep -a "ANS $id" $L | tail -1); [ -n "$r" ] && break; done; echo "${r#*ANS }" | cut -c1-900

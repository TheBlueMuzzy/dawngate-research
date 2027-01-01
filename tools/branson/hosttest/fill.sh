#!/bin/bash
# puts both mods, as they are now, into the match test copy
M=C:/Users/joebr/AppData/Local/Temp/claude/s/579200399300/scratchpad/mods; T=/c/Users/joebr/Documents/dev/research/dawngate/tools; D=C:/Games/Beryl-Dev
[ -d B:/Dawngate/Beryl-Dev/game ] && { D=B:/Dawngate/Beryl-Dev; M=$D/testsetup/fill-mods; T=/b/Dawngate/Beryl-Dev/repo/tools; }   # the PC, the laptop
M=${MODS:-$M}; mkdir -p $M; node $T/branson/make.js >/dev/null && rm -rf "${M:?}/branson" "${M:?}/beryl" && cp -r $T/branson/mod/branson $T/beryl/mod/beryl $M/
O=$($D/build/mapsetup.exe --mods $M $D/testhost/Dawngate 2>&1); echo "$O" | grep -E "mods|left out|failed|new shapers"
# a mod the setup refuses is left out, and every test then checks nothing (2026-12-30: mapsetup.exe older than the launcher)
echo "$O" | grep -q "left out" && { echo "STOP: a mod was left out. Rebuild mapsetup.exe (go build ./tools/mapsetup) or fix mod.json"; exit 1; }; exit 0

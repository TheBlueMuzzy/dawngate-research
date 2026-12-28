#!/bin/bash
# puts both mods, as they are now, into the match test copy
M=C:/Users/joebr/AppData/Local/Temp/claude/s/579200399300/scratchpad/mods; T=/c/Users/joebr/Documents/dev/research/dawngate/tools
M=${MODS:-$M}; mkdir -p $M; node $T/branson/make.js >/dev/null && cp -r $T/branson/mod/branson $T/beryl/mod/beryl $M/
/c/Games/Beryl-Dev/build/mapsetup.exe --mods $M C:/Games/Beryl-Dev/testhost/Dawngate 2>&1 | grep -E "mods|left out|failed|new shapers"

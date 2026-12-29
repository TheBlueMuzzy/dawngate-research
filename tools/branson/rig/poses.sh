#!/bin/bash
# bash poses.sh: Branson's own moves as his mod.json has them now -> art/own.json for the viewer
export PATH=/c/Games/Beryl-Dev/go/bin:$PATH BERYL_COPY=C:/Games/Beryl-Dev/testhost/Dawngate; S=C:/Users/joebr/AppData/Local/Temp/claude/s/579200399300/scratchpad
D=$(mktemp -d -p $S own.XXXX); mkdir -p $D/mods $D/b; T=/c/Users/joebr/Documents/dev/research/dawngate/tools/branson; node $T/make.js >/dev/null; cp -r $T/mod/branson $D/mods/
cd /c/Games/Beryl-Dev/source/server; BRANSON_MOD=$D/mods/branson OWN_MOVES=$D/b go test ./internal/setup/modc -count=1 -run TestBransonMoves 2>&1 | tail -${1:-8}
OWN_MOVES=$D/b MOVES_OUT=C:/Games/Branson-Art/work/art/own.json go test ./internal/setup/skins -count=1 -run TestOwnPoses 2>&1 | tail -4; ls $D/b | wc -l

#!/bin/bash
# bash round.sh "<seconds test>"...: real client (twice if the menu was too slow), aura pictures, W by key; then the match tests
gone() { ! tasklist | grep -qiE "Dawngate.exe|Start-Client.exe"; }
gone || { echo "a game is open"; exit 1; }
cd /c/Games/Branson-Test; r=$(bash match.sh | tail -1); echo "$r"; grep FAILED out/client.txt | head -3
case "$r" in *NOT*) r=$(bash enter.sh | tail -1); echo "$r";; esac
case "$r" in *NOT*) ;; *) bash ${LOOK:-auras.sh} | grep -v window; bash wtest.sh | grep -v window;; esac; echo "CLIENT DONE $(date +%T)"
for i in $(seq 110); do gone && break; sleep 4; done; gone || { echo "still open"; exit 1; }
cd /c/Users/joebr/Documents/dev/research/dawngate/tools/branson/hosttest
for t in "$@"; do bash run.sh $t 2>&1 | grep -E "^==|WRONG|ERROR|ALLDONE"; done; echo FINISHED

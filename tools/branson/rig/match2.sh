#!/bin/bash
# bash match.sh: a new test match, muted, level 20, ready to use
cd /c/Games/Branson-Test; (timeout 330 bash quiet.sh > out/quiet.txt 2>&1 &); timeout 260 bash start2.sh; timeout 200 bash enter.sh

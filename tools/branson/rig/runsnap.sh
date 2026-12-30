#!/bin/bash
# bash runsnap.sh: he runs; 6 pictures of his run from close up, and in slow motion the hips
cd /c/Games/Branson-Test; rm -f out/mon/w_*.png
bash ask.sh "modifier_Branson_Passive.WipeShield(b) b.held=1 return 1" >/dev/null
for i in 1 2 3 4 5 6; do x=0.8; [ $((i%2)) = 0 ] && x=0.2; bash d.sh - active:1 rclick:$x,0.45 wait:$((500+i*90)) >/dev/null; bash d.sh w_$i >/dev/null; done
"/c/Program Files/Autodesk/Maya2027/bin/mayapy.exe" C:/Games/Branson-Art/work/zoom.py C:/Games/Branson-Test/out/mon/wsheet.png w_1,.5,.42,.13 w_2,.5,.42,.13 w_3,.5,.42,.13 w_4,.5,.42,.13 w_5,.5,.42,.13 w_6,.5,.42,.13

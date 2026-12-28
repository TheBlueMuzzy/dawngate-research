# Only her shape again, on the texture that is already painted (seconds, not minutes):
# mayapy shape.py <work folder> <concept picture> [draft or half, as the texture was made] [head=1.18] [up=0] (the hair's size and height; the head itself: the tables in head.py)
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
s = open(os.path.join(here, 'body.py'), encoding='utf8').read(); a = s.index('p = Paint(m, SIZE'); b = s.index('# ---- out ----')
exec(compile(s[:a] + s[b:], 'body.py without the paint', 'exec'))

# The ground broken by the big shield: mayapy broken.py <out.png>. Beryl's cracks (../../beryl/art/fxpics.py), but around a slot as long as the shield is wide.
# The picture is WIDE metres across; the slot lies along x
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'beryl', 'art'))
from artkit import *
WIDE, LONG, THICK, OUT = 10.0, 2.75, .55, 1.75      # metres: the picture, half the slot's length and thickness, how far it breaks around it
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
n = 1024; a = ((np.arange(n) + .5) / n * 2 - 1) * WIDE / 2; X, Y = np.meshgrid(a, a); P = np.stack([X, Y, X * 0], -1) / 3
rough = (fbm(P, 4, 21) - .5) * .5
cx, cy = np.clip(X, -LONG, LONG), np.clip(Y, -THICK, THICK); dx, dy = X - cx, Y - cy; d = np.hypot(dx, dy)     # the nearest point of the slot, and how far from it
warp = (fbm(P, 3, 2)[..., None] - .5) * .25 + (fbm(P + 9, 11, 6)[..., None] - .5) * .05
# slabs: small at the slot, larger outwards, stretched away from it
L = np.log(d + .35) * 1.5; k = 1 / np.maximum(d, 1e-3)
Q = np.stack([cx * .95 + dx * k * (L + 1.6) * .9, cy + dy * k * (L + 1.6), X * 0], -1) + warp
d1, d2, ci = cells(Q, 1.75, 12); e = d2 - d1; q1, q2, _ = cells(P + warp, 7, 5); hair = q2 - q1
ragged = d + rough * 1.5 + (ci - .5) * .6; stay = 1 - ss(OUT * .85, OUT, ragged)
w = .035 + .16 * np.exp(-(d / .5) ** 2); gap = 1 - ss(w * .5, w, e); lip = (1 - ss(w, w + .10, e)) * (1 - gap)
gy, gx = np.gradient(d1 + .3 * fbm(P, 9, 8)); lit = np.clip(.5 + (gx * .5 + gy * .8) * 70, 0, 1); stone = fbm(P, 16, 31)
col = np.array([.40, .34, .28]) * (.62 + .5 * stone[..., None]) * (.80 + .45 * (ci[..., None] - .5)) * (.72 + .55 * lit[..., None])
moss = ss(.52, .64, fbm(P, 3.3, 41) + .10 * ss(.8, 1.6, d)) * ss(.6, 1.2, d); col = col * (1 - .7 * moss[..., None]) + np.array([.26, .34, .13]) * (.55 + .9 * fbm(P, 30, 44)[..., None]) * .7 * moss[..., None]
col = col * (1 - .35 * lip[..., None]) + np.array([.62, .56, .48]) * (.5 * lip * lit)[..., None]
col = col * (1 - .55 * (1 - ss(.03, .07, hair)) * ss(.5, .7, stone))[..., None]
dark = np.maximum(gap, 1 - ss(.0, .16, d + rough * .35)); col = col * (1 - dark[..., None]) + np.array([.045, .035, .03]) * dark[..., None]
col *= (1 - .45 * np.exp(-(d / .55) ** 2))[..., None]
alpha = np.maximum(stay * (.9 - .15 * moss), dark * (1 - ss(OUT, OUT * 1.45, d + rough)) * .9)
edge = 1 - ss(.93, .98, np.maximum(np.abs(X), np.abs(Y)) / (WIDE / 2))
png(sys.argv[1], np.concatenate([np.clip(col, 0, 1), np.clip(alpha * edge, 0, 1)[..., None]], 2))

# The pillar's effect pictures: mayapy fxpics.py <out folder> [flame|ring|cracks|spark|smoke ...]
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *
out = sys.argv[1]; want = sys.argv[2:] or ['flame', 'ring', 'cracks', 'spark', 'smoke']
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def grid(n): a = (np.arange(n) + .5) / n * 2 - 1; return np.meshgrid(a, a)
def rgba(rgb, a): return np.concatenate([np.broadcast_to(rgb, a.shape + (3,)), a[..., None]], 2)
def sheet(frames, k): return np.concatenate([np.concatenate(frames[i * k:i * k + k], 1) for i in range(k)], 0)

def flame():  # 4 x 4 frames of one curling tongue of aether, the last leading into the first
    n, F = 128, 16; X, Y = grid(n); up = (1 - Y) / 2; frames = []  # up: 0 at the foot, 1 at the tip
    def at(t):  # t in frames; the noise climbs through the tongue
        P = lambda sx, sy, v, s: np.stack([X * sx, up * sy - t / F * v, np.full_like(X, s)], -1)
        sway = (noise(P(.35, 1.7, 2.2, .5), 1, 3) - .5) * 1.5 * up ** .8 + (noise(P(.8, 4.2, 4.0, 2.5), 1, 5) - .5) * .5 * up
        x = X - sway; body = .30 * (1 - up) ** .85 * (.55 + .45 * ss(0, .3, up)) + .015
        core = np.exp(-(x / body) ** 2 * 1.2); holes = fbm(np.stack([x * 2.6, up * 3.4 - t / F * 3.4, np.full_like(X, 7.)], -1), 1, 11, 3)
        side = np.exp(-((x - .30 * np.sin(up * 5 + 1) * up) / (.07 + .1 * (1 - up))) ** 2) * ss(.1, .3, up) * (1 - ss(.5, .85, up))
        v = core * ss(.30, .66, holes + .22 * (1 - up)) + .55 * side * ss(.4, .65, holes)
        rim = np.exp(-((np.abs(x) - body * .85) / (.035 + .03 * up)) ** 2) * ss(.35, .6, holes)
        return (v + .5 * rim) * ss(.02, .34, up) * (1 - ss(.80, .97, up)) * (1 - ss(.8, .97, np.abs(X)))
    for f in range(F):
        w = f / F; frames.append(np.clip(at(f) * (1 - w) + at(f - F) * w, 0, 1.2) / 1.2)
    v = sheet(frames, 4); png(out + '/flame.png', rgba(np.repeat((.55 + .45 * v)[..., None], 3, 2) * ss(0, .25, v)[..., None], np.clip(v * 1.15, 0, 1)))

def lines(n):  # distance helpers for the ring drawing, in units of the ring's own radius
    X, Y = grid(n); X, Y = X / .92, Y / .92; return X, Y, np.hypot(X, Y), np.arctan2(Y, X)
def stroke(d, w, halo): return np.maximum(1 - ss(w * .55, w * 1.25, d), .42 * np.exp(-(d / halo) ** 2) + .16 * np.exp(-(d / (halo * 2.6)) ** 2))
def seg(X, Y, a, b):
    a, b = np.array(a, float), np.array(b, float); e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1); return np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1])

def ring():
    # outer: the true edge of the circle. inner: his drawing, a ring that swells into points, with diamonds and squares
    n = 1024; X, Y, R, A = lines(n); wisp = fbm(np.stack([X * 5, Y * 5, X * 0], -1), 1, 4)
    v = stroke(np.abs(R - .985), .0085, .02); v = np.maximum(v, .7 * stroke(np.abs(R - .955 - .012 * np.sin(A * 9 + 5 * wisp)), .0035, .009))
    v = np.maximum(v, .30 * ss(.84, .985, R) * (R < .985) * ss(.35, .75, wisp))
    png(out + '/ring_edge.png', rgba(1.0, np.clip(v, 0, 1) * (R < 1.085)))
    q = np.pi / 4; a4 = (A + q) % (2 * q) - q  # quarter turns: points at 0, 90 ...; squares at 45 ...
    v = np.zeros_like(R)
    for r0, w in ((.64, .008), (.70, .0045)):
        tip = np.exp(-(np.abs(a4) / .085) ** .95) * (.02 if r0 < .67 else .20); dip = 0
        v = np.maximum(v, stroke(np.abs(R - r0 - tip + dip) / np.sqrt(1 + (tip * 11) ** 2 * (np.abs(a4) > .004)), w, .016))
    for k in range(4):
        t = k * np.pi / 2; c, s = np.cos(t), np.sin(t); U, W = X * c + Y * s, -X * s + Y * c
        d = np.minimum.reduce([seg(U, W, p, e) for p, e in (((.655, 0), (.725, .030)), ((.725, .030), (.805, 0)), ((.805, 0), (.725, -.030)), ((.725, -.030), (.655, 0)))]); v = np.maximum(v, stroke(d, .006, .013))
        t += np.pi / 4; c, s = np.cos(t), np.sin(t); U, W = X * c + Y * s - .755, -X * s + Y * c
        v = np.maximum(v, stroke(np.abs(np.maximum(np.abs(U), np.abs(W)) - .042), .006, .013)); v = np.maximum(v, stroke(np.hypot(U, W), .009, .012))
        v = np.maximum(v, stroke(np.minimum(seg(U, W, (-.115, 0), (-.05, 0)), seg(U, W, (.05, 0), (.12, 0))), .0045, .01))
    png(out + '/ring_runes.png', rgba(1.0, np.clip(v, 0, 1) * (R < 1)))

def cracks():
    n = 1024; X, Y = grid(n); R = np.hypot(X, Y); A = np.arctan2(Y, X); P = np.stack([X, Y, X * 0], -1); warp = (fbm(P, 3, 2)[..., None] - .5) * .25 + (fbm(P + 9, 11, 6)[..., None] - .5) * .05
    # slabs: cells that grow outwards, stretched along the blast
    L = np.log(R + .12) * 2.1; Q = np.stack([np.cos(A) * (L + 3.4), np.sin(A) * (L + 3.4), X * 0], -1) + warp; d1, d2, ci = cells(Q, 1.75, 12); e = d2 - d1
    q1, q2, _ = cells(P + warp, 7, 5); hair = q2 - q1
    ragged = R + (fbm(P, 4, 21) - .5) * .5 + (ci - .5) * .22; stay = 1 - ss(.66, .74, ragged)
    w = .035 + .13 * np.exp(-(R / .33) ** 2); gap = 1 - ss(w * .5, w, e); lip = (1 - ss(w, w + .10, e)) * (1 - gap)
    gy, gx = np.gradient(d1 + .3 * fbm(P, 9, 8)); lit = np.clip(.5 + (gx * .5 + gy * .8) * 70, 0, 1)
    stone = fbm(P, 16, 31); base = np.array([.40, .35, .30]) * (.62 + .5 * stone[..., None]) * (.80 + .45 * (ci[..., None] - .5)) * (.72 + .55 * lit[..., None])
    moss = ss(.50, .62, fbm(P, 3.3, 41) + .10 * ss(.3, .7, R)) * ss(.25, .5, R); green = np.array([.26, .36, .12]) * (.55 + .9 * fbm(P, 30, 44)[..., None]); col = base * (1 - .8 * moss[..., None]) + green * .8 * moss[..., None]
    col = col * (1 - .35 * lip[..., None]) + np.array([.62, .56, .48]) * (.5 * lip * lit)[..., None]
    col = col * (1 - .55 * (1 - ss(.03, .07, hair)) * ss(.5, .7, stone))[..., None]
    glow = np.exp(-(R / .30) ** 2) * gap; col = col * (1 - gap[..., None]) + np.array([.045, .035, .03]) * gap[..., None] + np.array([.10, .75, .58]) * (glow * .8)[..., None]
    soot = np.exp(-(R / .30) ** 4) * .45; col *= (1 - soot * (1 - glow))[..., None]
    a = stay * (.86 - .15 * moss); a = np.maximum(a, gap * (1 - ss(.72, .92, R + (fbm(P, 6, 3) - .5) * .3)) * .9); png(out + '/cracks.png', rgba(np.clip(col, 0, 1), np.clip(a, 0, 1) * (R < .97)))

def spark():
    X, Y = grid(64); R = np.hypot(X, Y); v = np.exp(-(R / .16) ** 2) + .45 * np.exp(-(R / .42) ** 2) + .5 * np.exp(-np.abs(X) / .30 - np.abs(Y) / .035) + .5 * np.exp(-np.abs(Y) / .30 - np.abs(X) / .035)
    v = np.clip(v, 0, 1) * (1 - ss(.75, .98, R)); png(out + '/spark.png', rgba(np.repeat(v[..., None], 3, 2), v))

def smoke():  # 2 x 2 different puffs
    f = []
    for k in range(4):
        X, Y = grid(128); P = np.stack([X, Y, X * 0 + k * 5.0], -1); R = np.hypot(X, Y) + (fbm(P, 2.2, 60 + k) - .5) * .8; a = 1 - ss(.25, .8, R); lit = fbm(P + [.10, .16, 0], 3, 70 + k) - fbm(P, 3, 70 + k)
        f.append(rgba(np.clip(.72 + 1.6 * lit + .12 * -Y, 0, 1)[..., None] * np.array([1, .98, .95]), a * .85 * (1 - ss(.85, .99, np.hypot(X, Y)))))
    png(out + '/smoke.png', sheet(f, 2))
list(WORK.map(lambda k: globals()[k](), [])); [globals()[k]() for k in want]

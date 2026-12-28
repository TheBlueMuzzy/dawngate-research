# Beryl's pillar: mayapy pillar.py <out folder>
import sys, os, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True); t0 = time.time()
SIZE = 512 if 'draft' in sys.argv else 1024
rg = np.random.default_rng(11)

# ---- the crystal: what is left inside many slanted cuts ----
planes = []
def tier(n, z, r, lean, turn, wob=.06):
    for i in range(n):
        a = 2 * np.pi * (i + turn) / n + rg.uniform(-.13, .13); l = np.radians(lean + rg.uniform(-4, 4))
        nn = np.array([np.cos(a) * np.cos(l), np.sin(a) * np.cos(l), np.sin(l)]); planes.append((nn, nn @ np.array([np.cos(a) * r, np.sin(a) * r, z]) * (1 + rg.uniform(-wob, wob) * .5)))
tier(7, .5, 1.72, -32, .0)      # cut in under the foot
tier(8, 2.0, 1.86, 3, .3)
tier(8, 4.6, 1.74, 9, .8)
tier(8, 5.9, 1.46, 19, .3)
tier(7, 6.9, 1.08, 31, .7)
tier(5, 7.8, .62, 46, .2)
planes.append((np.array([0, 0, -1.0]), .5))
crystal = polytope(planes, 'crystal')
def radius(z, a):  # how far out the crystal reaches
    d = np.array([np.cos(a), np.sin(a), 0]); return min((e - n[2] * z) / (n @ d) for n, e in ((unit(q), w) for q, w in planes) if n @ d > 1e-3)
m = Mesh(); m.add(crystal)
# smaller crystals breaking out at the foot
for a, l, s in ((.75, 40, .62), (2.4, 52, .5), (3.95, 38, .66), (5.5, 50, .5)):
    pl = [(np.array([np.cos(b), np.sin(b), .1]), .5) for b in np.linspace(0, 2 * np.pi, 5, endpoint=False) + a] + [(np.array([np.cos(b), np.sin(b), .85]), 1.25) for b in np.linspace(0, 2 * np.pi, 5, endpoint=False) + a + .4] + [(np.array([0, 0, -1.0]), .8)]
    m.add(polytope(pl, 'crystal'), rot([-np.sin(a), np.cos(a), 0], l) * s, [np.cos(a) * 1.3, np.sin(a) * 1.3, .2])

# ---- the tech: two riveted bands, brackets, gear, glass tube, tuning fork ----
band = {}
for z in (3.3, 4.12):
    m.add(lathe([(1.86, 0), (2.06, .0), (2.12, .08), (2.12, .44), (2.06, .52), (1.86, .52)], 16, 'bronze', smooth=False), rot([0, 0, 1], 11), [0, 0, z], share=band)
br, bolt = {}, {}
for i in range(4):
    a = np.radians(45 + 90 * i); R = rot([0, 0, 1], 90 * i + 45 + 90)
    b = Mesh(); b.add(box((.6, .24, 1.9), 'steel')); b.add(box((.74, .3, .34), 'steel'), t=[0, .02, .78]); m.add(b, R, [np.cos(a) * 2.14, np.sin(a) * 2.14, 3.02], share=br)
    for z in (3.2, 4.72): m.add(lathe([(.15, 0), (.15, .08), (.08, .14), (0, .14)], 6, 'bronze', smooth=False), R @ rot([1, 0, 0], 90), [np.cos(a) * 2.27, np.sin(a) * 2.27, z], share=bolt)
def outward(a): return rot([0, 0, 1], np.degrees(a) + 90) @ rot([1, 0, 0], 90)  # z points out of the pillar
# gear on the front left
g = Mesh(); k = 12
for i in range(k):
    t = 2 * np.pi * i / k; w = np.pi / k * .52; P = lambda r, u, z: np.array([r * np.cos(u), r * np.sin(u), z])
    t2 = t + 2 * np.pi / k
    for z0, z1 in ((0, .24),):
        c = g.chart(); o = [P(.6, t - w, 0), P(.82, t - w * .7, 0), P(.82, t + w * .7, 0), P(.6, t + w, 0), P(.6, t2 - w, 0)]; hi = [q + [0, 0, z1] for q in o]
        g.face([P(.36, t - w, z1), hi[0], hi[3], P(.36, t + w, z1)], 'bronze', uv=[[.36, -.12], [.6, -.2], [.6, .2], [.36, .12]], hard=[False, False, False, True], chart=c, seed=1)
        g.face([hi[0], hi[1], hi[2], hi[3]], 'bronze', uv=[[.6, -.2], [.82, -.12], [.82, .12], [.6, .2]], hard=[True, True, True, False], chart=c, seed=1)
        g.face([P(.36, t + w, z1), hi[3], hi[4], P(.36, t2 - w, z1)], 'bronze', seed=1)
        for q in range(4): g.face([o[q], o[q + 1], hi[q + 1], hi[q]], 'bronze', seed=2)
        g.face([P(.36, t2 - w, 0), P(.36, t + w, 0), P(.36, t + w, z1), P(.36, t2 - w, z1)], 'bronze', seed=2); g.face([P(.36, t + w, 0), P(.36, t - w, 0), P(.36, t - w, z1), P(.36, t + w, z1)], 'bronze', seed=2)
one = Mesh(); sh = {}
g.add(lathe([(.17, .0), (.17, .32), (.1, .38), (0, .38)], 8, 'bronze'))
for i in range(3): g.add(box((.12, .74, .12), 'bronze'), rot([0, 0, 1], 60 * i), [0, 0, .06])
GA = np.radians(-90 - 24); m.add(g, outward(GA), [np.cos(GA) * 2.2, np.sin(GA) * 2.2, 3.95])
# tube and fork on the right
TA = np.radians(-14); dr = np.array([np.cos(TA), np.sin(TA), 0]); at = lambda r, z: dr * r + np.array([0, 0, z])
m.add(tube([at(2.0, 3.6), at(2.3, 3.6), at(2.42, 3.3), at(2.62, 3.12), at(2.8, 3.25), at(2.82, 3.6)], .1, 6, 'copper'))
m.add(lathe([(.16, 0), (.36, .2), (.36, .46), (.27, .5)], 10, 'bronze'), t=at(3.0, 3.55))
m.add(lathe([(.25, 0), (.27, .75), (.2, .98), (.08, 1.08)], 10, 'glass'), t=at(3.0, 4.05))
m.add(lathe([(.1, 0), (.1, .1), (.04, .16), (.04, .32), (0, .34)], 6, 'bronze'), t=at(3.0, 5.12))
FA = np.radians(8); dr = np.array([np.cos(FA), np.sin(FA), 0])
m.add(tube([at(radius(5.1, FA) - .15, 5.1), at(2.0, 5.1), at(2.2, 5.2), at(2.24, 5.6)], .085, 6, 'copper'))
side = dr  # the prongs side by side, seen from the front
for s in (-1, 1): m.add(tube([at(2.24, 5.58), at(2.24, 5.62) + side * s * .17, at(2.24, 5.8) + side * s * .24, at(2.24, 6.9) + side * s * .24], .065, 5, 'copper'))
# ---- four boosters at the foot ----
B = Mesh()
B.add(lathe([(.4, -.02), (.56, .0), (.6, .12), (.6, .85), (.5, 1.1), (.28, 1.24), (0, 1.27)], 10, 'bronze'))
B.add(box((.56, .16, .62), 'vent'), t=[0, -.58, .2])
B.add(box((.86, .7, .3), 'steel', (.9, .9), .1), t=[0, .22, 1.0])
B.add(lathe([(.24, 0), (.24, .1), (.12, .16), (0, .16)], 8, 'steel', smooth=False), rot([0, 1, 0], 90), [.56, 0, .5])
B.add(lathe([(.24, 0), (.24, .1), (.12, .16), (0, .16)], 8, 'steel', smooth=False), rot([0, 1, 0], -90), [-.56, 0, .5])
B.add(lathe([(0, -.35), (.4, -.86), (.52, -.88), (.52, -.62), (.45, -.57), (.5, -.52), (.5, -.3), (.43, -.25), (.48, 0)], 12, 'nozzle', mats=['fire'] + ['nozzle'] * 7))
bs = {}
for i in range(4):
    a = np.radians(45 + 90 * i); R = rot([0, 0, 1], 90 * i + 45 + 90) @ rot([1, 0, 0], -33)
    m.add(B, R, [np.cos(a) * 2.28, np.sin(a) * 2.28, .92], share=bs)

k = pack(m, SIZE, 3, {'crystal': 1.0, 'bronze': 1.15, 'steel': 1.0, 'nozzle': 1.0, 'copper': .9, 'fire': .8, 'glass': 1.2, 'vent': 1.2})
r = raster(m, SIZE); P, N, E, C = r['P'], r['N'], r['E'], r['C']; on = r['on']
ao = shade(m, r, 6 * SIZE // 1024, 40, 2.2, ground=-.1); print('tris', m.tris(), 'texels a unit %.0f' % k, 'filled %.2f' % on.mean(), '%.0f s' % (time.time() - t0))

# ---- paint: only the texels in use, as one long list ----
for k_ in ('P', 'N', 'E', 'M', 'S', 'C'): r[k_] = r[k_][on]
P, N, E, C, ao = (q.astype(np.float32) for q in (r['P'], r['N'], r['E'], r['C'], ao[on])); is_ = lambda q: r['M'] == r['mats'].index(q); n_ = len(P)
def full(a): o = np.zeros((SIZE, SIZE) + a.shape[1:]); o[on] = a; return o
c = lambda *v: np.array(v) / 255.0
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
D = np.zeros((n_, 3)); G = np.zeros(n_); Sp = np.zeros((n_, 3)); H = np.zeros(n_)
facet = np.random.default_rng(5).random(4000)[r['S'] % 4000]; facet2 = np.random.default_rng(6).random(4000)[r['S'] % 4000]
light = N @ unit([-.45, -.6, .66]); wob = fbm(P, 1.6, 3); fine = fbm(P, 7, 9, 3); dirt = ss(.55, .75, fbm(P, 2.7, 31)); scr = ss(.8, .86, noise(P @ rot([1, 1, 0], 40).T * [1, 9, 1], 2.2, 5))
# crystal: every facet its own value, light falling through it, inner cracks and clouds, bright edges
w = is_('crystal')
base = .16 + .32 * light + .55 * (facet - .5) + .16 * ss(1, 8, P[..., 2]) + .55 * (wob - .5) + .22 * (C @ np.array([.55, .8]) - .6)
col = mix(c(4, 44, 56), c(10, 96, 98), ss(-.05, .3, base)); col = mix(col, c(28, 152, 126), ss(.25, .55, base)); col = mix(col, c(112, 222, 176), ss(.55, .95, base))
green = ss(.52, .7, fbm(P + 40, .8, 21)) * .55; col = mix(col, col * .55 + c(58, 190, 96) * .5, green)
Q = P * [1, 1, .55] + (fbm(P, 1.1, 4)[..., None] - .5) * .9; d1, d2, ci = cells(Q, .95, 3); inner = 1 - ss(0, .10, d2 - d1)
col = mix(col, col * .72, ss(.5, .9, ci) * .55); col = mix(col, c(168, 244, 214), inner * .30 * ss(.2, .7, base + .2))
streak = ss(.62, .8, noise(P * [3.2, 3.2, .55], 1.3, 8)) * ss(.3, .7, base); col = mix(col, c(190, 250, 224), streak * .28)
up = ss(-.6, .5, light); edge = 1 - ss(.008, .04, E + (fine - .5) * .05); halo = 1 - ss(.03, .32, E)
col = mix(col, c(120, 232, 196), halo * .34); col = mix(col, c(176, 246, 222), edge * (.2 + .6 * up) * ss(.3, .6, wob + .1 * up))
D[w] = col[w]; G[w] = (.10 + .26 * ss(.3, .9, base) + .15 * edge + .08 * halo)[w]; Sp[w] = (mix(c(60, 90, 90), c(200, 235, 225), ss(.3, .9, base)))[w]; H[w] = (edge * .4)[w]
# metals: warm dark hollows, worn bright edges, brushed streaks
def metal(q, dark, mid, lit, hi, wear=1.0, spec=.5):
    w = is_(q); v = .40 + .34 * light + .5 * (wob - .5) + .22 * (fine - .5) + .12 * (facet2 - .5) + .16 * (C[..., 1] - .5)
    a = mix(dark, mid, ss(.05, .45, v)); a = mix(a, lit, ss(.45, .9, v)); ed = (1 - ss(.01, .05, E + (fine - .5) * .05)) * wear; inn = ss(.05, .09, E) * (1 - ss(.09, .17, E))
    a = mix(a, dark, inn * .3); a = mix(a, hi, ed * (.45 + .45 * up)); grime = dirt; a = mix(a, dark * .8, grime * .4)
    a = mix(a, hi, scr * .12)
    D[w] = a[w]; Sp[w] = (a * spec + ed[..., None] * .35)[w]; H[w] = (-.5 * (1 - ss(0, .05, E)) - .1 * grime)[w]
metal('bronze', c(52, 27, 14), c(134, 80, 34), c(196, 134, 62), c(250, 214, 136), 1, .7)
metal('vent', c(52, 27, 14), c(134, 80, 34), c(196, 134, 62), c(250, 214, 136), 1, .7)
metal('copper', c(58, 26, 16), c(150, 78, 42), c(212, 134, 78), c(255, 206, 156), .5, .8)
metal('steel', c(26, 28, 34), c(70, 74, 84), c(116, 122, 134), c(188, 198, 208), 1, .7)
metal('nozzle', c(20, 20, 26), c(54, 55, 64), c(98, 102, 112), c(170, 178, 188), 1, .6)
# rivets along the bands: round heads with a lit top and a shadow under them
w = is_('bronze') & (np.abs(np.hypot(P[..., 0], P[..., 1]) - 2.1) < .05) & (np.abs(N[..., 2]) < .3) & (P[..., 2] > 3.2) & (P[..., 2] < 4.7)
ang = (np.arctan2(P[..., 1], P[..., 0]) * 16 / (2 * np.pi) + .0) % 1 - .5; zz = np.where(P[..., 2] > 4.0, P[..., 2] - 4.38, P[..., 2] - 3.56); xx = ang * 2 * np.pi * 2.1 / 16; dd = np.hypot(xx, zz)
hd = 1 - ss(.075, .10, dd); sh_ = (1 - ss(.08, .17, np.hypot(xx, zz + .045))) * (1 - hd); lt = 1 - ss(.0, .07, np.hypot(xx + .025, zz - .035))
q = mix(D, c(44, 22, 12), sh_ * .75); q = mix(q, c(176, 116, 54), hd); q = mix(q, c(255, 226, 158), lt * hd * .9); D[w] = q[w]; H[w] += hd[w] * 1.2
# vents on the boosters
w = is_('vent') & (C[:, 0] > .16) & (C[:, 0] < .84); st = np.abs((C[:, 1] * 4) % 1 - .5); D[w] = mix(D, c(16, 12, 12), 1 - ss(.24, .3, st))[w]
w = is_('fire'); t = ss(0, 1, C[..., 1]); D[w] = mix(c(120, 235, 255), c(255, 120, 40), t)[w]; G[w] = 1
w = is_('glass'); core = np.exp(-((C[..., 0] % .2 - .1) / .035) ** 2); coil = ss(.4, .9, np.sin(P[..., 2] * 34) * .5 + .5) * ss(4.25, 4.35, P[..., 2]) * (1 - ss(4.75, 4.85, P[..., 2]))
gl = mix(c(40, 110, 112), c(146, 232, 214), .35 + .4 * light + .3 * (wob - .5)); gl = mix(gl, c(226, 255, 244), np.clip(coil + .3 * core, 0, 1)); D[w] = gl[w]; G[w] = (.45 + .5 * coil)[w]; Sp[w] = .85
# shade in the hollows, a little teal light thrown on the metal, a darker foot
A = np.clip(ao, 0, 1); cr = is_('crystal'); f = np.where(cr | is_('glass') | is_('fire'), .62 + .38 * A, .30 + .75 * A)[..., None]; D *= np.minimum(f, 1.06)
met = ~(cr | is_('glass') | is_('fire')); D += (np.where(met, (1 - A) * .16, 0))[..., None] * c(60, 220, 180)
D *= (1 - .28 * (1 - ss(-.3, 1.3, P[..., 2])))[..., None]; D = np.clip(D, 0, 1)
D += ((fbm(P, 22, 50, 2) - .5) * .05)[..., None]; Sp *= (.35 + .65 * A)[..., None]
grow = lambda a: spread(full(a), on, 10)
png(out + '/pillar_D.png', np.concatenate([grow(np.clip(D, 0, 1)), grow(G[..., None])], 2)); png(out + '/pillar_S.png', grow(np.clip(Sp, 0, 1))); png(out + '/pillar_N.png', spread(bump(full(H), dict(on=on), 1.4), on, 10))
print('verts, tris', save(m, out + '/pillar.json', SIZE), '%.0f s' % (time.time() - t0))

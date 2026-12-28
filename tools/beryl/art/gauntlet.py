# Beryl's crystal gauntlets, on the bones of Renzo's arms: mayapy gauntlet.py <out folder> [draft]
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True); t0 = time.time(); SIZE = 256 if 'draft' in sys.argv else 512
FORE, HAND = 'arm_2', 'arm_3'
# in the arm's own frame: z from the elbow (0) down to the wrist (1.02) and the fist, x to the back of the hand, y forward (the thumb's side)
def prism(r, length, tip, n=6, turn=0.0, flat=1.0, seed=0):
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, n, endpoint=False) + turn
    pl = [(np.array([np.cos(b), np.sin(b) * flat, .05]), r * g.uniform(.88, 1.08)) for b in a] + [(np.array([np.cos(b + .3), np.sin(b + .3), tip]), length * tip / np.hypot(1, tip) * g.uniform(.94, 1.04)) for b in a[::1]] + [(np.array([0, 0, -1.0]), .12)]
    return polytope(pl, 'crystal')
def block(size, bevel, mat='crystal', seed=0):
    # a chunky cut stone: a box with every edge planed off
    g = np.random.default_rng(seed); s = np.asarray(size) / 2; pl = []
    for i in range(3):
        for e in (-1, 1): v = np.zeros(3); v[i] = e; pl.append((v, s[i]))
    for i in range(3):
        for a in (-1, 1):
            for b in (-1, 1): v = np.zeros(3); j, k = (i + 1) % 3, (i + 2) % 3; v[j], v[k] = a, b; pl.append((v, (s[j] + s[k] - bevel * g.uniform(.8, 1.25)) / np.sqrt(2)))
    return polytope(pl, mat)
def shell(r0, r1, z0, z1, a0, a1, n, mat, thick=.07, rise=0.0):
    # a curved plate around the arm, from angle a0 to a1 (0 = the back of the hand); rise: how much its middle stands out
    m = Mesh(); a = np.radians(np.linspace(a0, a1, n + 1)); f = lambda r, t, i, z: np.array([(r + rise * np.sin(np.pi * i / n)) * np.cos(t), (r + rise * np.sin(np.pi * i / n)) * np.sin(t), z])
    lo, hi = [f(r0 + thick, t, i, z0) for i, t in enumerate(a)], [f(r1 + thick, t, i, z1) for i, t in enumerate(a)]; li, hi_ = [f(r0, t, i, z0) for i, t in enumerate(a)], [f(r1, t, i, z1) for i, t in enumerate(a)]
    ch = m.chart(); u = 0
    for i in range(n):
        w = np.linalg.norm(lo[i + 1] - lo[i]); nr = lambda t: np.array([np.cos(t), np.sin(t), (r0 - r1) / (z1 - z0)])
        m.face([lo[i], lo[i + 1], hi[i + 1], hi[i]], mat, unit([nr(a[i]), nr(a[i + 1]), nr(a[i + 1]), nr(a[i])]), [[u, 0], [u + w, 0], [u + w, z1 - z0], [u, z1 - z0]], [True, i == n - 1, True, i == 0], ch, seed=7); u += w
        m.face([li[i + 1], lo[i + 1], lo[i], li[i]][::-1][::-1], mat, seed=8); m.face([hi[i], hi[i + 1], hi_[i + 1], hi_[i]], mat, seed=8)
    m.face([li[0], lo[0], hi[0], hi_[0]], mat, seed=8); m.face([hi_[-1], hi[-1], lo[-1], li[-1]], mat, seed=8)
    return m
stud = lathe([(.075, 0), (.075, .03), (.04, .065), (0, .07)], 6, 'bronze', smooth=False)
polar = lambda r, a, z: np.array([r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z])
out_ = lambda a, lean=0: rot([0, 0, 1], a) @ rot([0, 1, 0], 90 - lean)  # z points away from the arm; lean: towards the elbow
f, h = Mesh(), Mesh()
# ---- the forearm ----
f.add(lathe([(.30, -.16), (.39, -.06), (.41, .35), (.38, .78), (.33, 1.0)], 10, 'steel'))                           # the dark core
cuff = [(.40, 0), (.53, 0), (.56, .03), (.56, .15), (.53, .18), (.40, .18)]
f.add(lathe(cuff, 12, 'bronze', smooth=False), t=[0, 0, -.16]); f.add(lathe([(r * .88, z) for r, z in cuff], 12, 'bronze', smooth=False), t=[0, 0, .74])
f.add(shell(.47, .43, .0, .78, -80, 80, 6, 'moss', .09, .07))                                                       # the big mossy plate on the outside
f.add(shell(.42, .39, .06, .72, 125, 215, 3, 'moss', .06))                                                          # a small one inside
sd = {}
for a in (-62, 62):
    for z in (.1, .68): f.add(stud, out_(a), polar(.56, a, z), share=sd)
for a in np.arange(0, 360, 45): f.add(stud, out_(a + 22) * .8, polar(.555, a + 22, -.07), share=sd)
# crystals that break out of the plate, leaning back to the elbow
for a, z, lean, r, L, s in ((4, .20, 48, .165, .98, 1), (-34, .30, 40, .105, .58, 2), (36, .26, 44, .115, .64, 3), (-8, .52, 30, .095, .46, 4), (22, .02, 62, .085, .5, 5)):
    f.add(prism(r, L, .75, 6, s * .5, 1, s), out_(a, lean), polar(.42, a, z))
# copper pipes along both sides and the little gear
for s in (-1, 1):
    f.add(tube([polar(.50, s * 98, -.02), polar(.60, s * 100, .12), polar(.56, s * 106, .34), polar(.60, s * 98, .56), polar(.50, s * 96, .76)], .042, 5, 'copper'))
f.add(tube([polar(.40, 118, .1), polar(.50, 120, .3), polar(.48, 118, .55), polar(.40, 116, .74)], .035, 5, 'copper'))
g = Mesh(); k = 8
for i in range(k): g.add(box((.075, .30, .055), 'bronze'), rot([0, 0, 1], 180 / k * i)) if i < k // 2 else None
g.add(lathe([(.115, 0), (.115, .075), (.06, .10), (0, .10)], 8, 'bronze', smooth=False)); f.add(g, out_(0), polar(.50, 0, .835))
# ---- the fist ----
W = 1.02
h.add(block((.52, .78, .62), .16, 'steel'), t=[-.05, 0, W + .32])                                                   # the palm
h.add(block((.17, .84, .56), .10, 'moss'), rot([0, 1, 0], -6), [.25, 0, W + .25])  # the back plate
h.add(lathe([(.36, 0), (.42, 0), (.44, .03), (.44, .10), (.40, .13), (.3, .13)], 10, 'bronze', smooth=False), t=[0, 0, W - .06])
h.add(prism(.13, .20, 1.0, 6, .3, 1, 9), out_(0), [.31, 0, W + .24])                                                # the stone on it
cone = lathe([(.085, 0), (.085, .05), (0, .17)], 6, 'bronze', smooth=False); cs = {}
for i in range(4):
    y = -.315 + .21 * i; big = 1.0 - .06 * abs(i - 1.7)
    h.add(block((.34, .205, .32 * big), .05, seed=i), rot([0, 1, 0], 12), [.17, y, W + .62])                          # knuckles
    h.add(block((.32, .20, .26 * big), .05, seed=i + 5), rot([0, 1, 0], -8), [-.12, y, W + .70])                      # the fingers' middles
    h.add(block((.20, .195, .34 * big), .045, seed=i + 9), rot([0, 1, 0], 4), [-.31, y, W + .50])                     # their tips, curled in
    h.add(cone, out_(0, -35), [.36, y, W + .47], share=cs)
h.add(block((.27, .23, .36), .05, seed=20), rot([1, 0, 0], -22), [-.08, .43, W + .30]); h.add(block((.32, .22, .24), .05, seed=21), rot([0, 1, 0], 24), [-.24, .47, W + .55])  # the thumb
# ---- onto both arms ----
E_, Wr = np.array([-1.34, -.24, 5.06]), np.array([-1.94, -.03, 4.26])  # the left arm; the right one is its mirror
z = unit(Wr - E_); y = unit(np.array([0, 1.0, 0]) - z * z[1]); x = np.cross(y, z); R = np.stack([x, y, z], 1); S = 1.0
if x[0] > 0: raise SystemExit('the back of the hand points in')
m = Mesh(); sf, sh = {}, {}
def put(o, bone, side, share):
    a = len(m.faces); m.add(o, R * S, E_, share=share)
    for q in m.faces[a:]:
        q['bone'] = bone + ('_L_1' if side > 0 else '_R_1')
        if side < 0:
            for key in ('p', 'n'): q[key] = (q[key] * [-1, 1, 1])[::-1]
            q['uv'], q['hard'] = q['uv'][::-1], (lambda v: v[::-1][1:] + v[::-1][:1])(list(q['hard']))
for side in (1, -1): put(f, FORE, side, sf); put(h, HAND, side, sh)
names = ['arm_2_L_1', 'arm_2_R_1', 'arm_3_L_1', 'arm_3_R_1']; idx = dict(zip(names, (18, 19, 30, 31)))
for q in m.faces: q['bone'] = idx[q['bone']]
k = pack(m, SIZE, 2 if SIZE < 512 else 3, {'crystal': 1.0, 'steel': .7, 'copper': .8, 'bronze': 1.0, 'moss': 1.1})
print('tris both', m.tris(), 'texels a unit %.0f' % k)
p = Paint(m, SIZE, 2.6, 1.0); p.crystal(); p.bronze(); p.copper(); p.steel(); p.moss(); p.finish(out + '/gauntlet')
print('verts, tris', save(m, out + '/gauntlet.json', SIZE), 'filled %.2f' % p.on.mean(), '%.0f s' % (time.time() - t0))

# Beryl's crystal gauntlets, on the bones of Renzo's arms: mayapy gauntlet.py <out folder> [draft]
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True); t0 = time.time(); SIZE = 256 if 'draft' in sys.argv else 512
# in the arm's own frame: z from the elbow (0) down to the wrist (1.02) and the fist, x to the back of the hand, y forward (the thumb's side)
polar = lambda r, a, z: np.array([r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z])
out_ = lambda a, lean=0: rot([0, 0, 1], a) @ rot([0, 1, 0], 90 - lean)  # z points away from the arm; lean: towards the fist, minus: the elbow
def spindle(r, up, down, n=6, seed=0, mat='crystal', flat=1.0, wide=.12):
    # a crystal pointed at both ends, widest near z = 0
    g = np.random.default_rng(seed); pl = []
    for i in range(n):
        a = 2 * np.pi * (i + g.uniform(-.16, .16)) / n; d = np.array([np.cos(a), np.sin(a) / flat, 0]); k = r * g.uniform(.9, 1.08)
        for h, s in ((up, 1), (down, -1)):  # one plane from the waist to each point, and a steeper one at the point
            v = d + [0, 0, s * k / h * .62]; pl.append((v, k / np.linalg.norm(v) * (1 + wide * .3))); v = d + [0, 0, s * k / h * 1.7]; pl.append((v, k * 1.7 / np.linalg.norm(v) * g.uniform(.97, 1.03)))
    return polytope(pl, mat)
def block(size, bevel, mat='crystal', seed=0):
    # a cut stone: a box with every edge planed off
    g = np.random.default_rng(seed); s = np.asarray(size) / 2; pl = []
    for i in range(3):
        for e in (-1, 1): v = np.zeros(3); v[i] = e; pl.append((v, s[i]))
    for i in range(3):
        for a in (-1, 1):
            for b in (-1, 1): v = np.zeros(3); j, k = (i + 1) % 3, (i + 2) % 3; v[j], v[k] = a, b; pl.append((v, (s[j] + s[k] - bevel * g.uniform(.8, 1.25)) / np.sqrt(2)))
    return polytope(pl, mat)
def plate(rows, cols, radius, top, bottom, rim=.055, high=.035, thick=.09, mat='bark', seed=0, rough=.025):
    # a rough plate wrapped around the arm with a raised metal rim. rows: (z, from angle, to angle); top, bottom: how far its
    # first and last row are pulled at every column (the jagged ends); radius(angle, z)
    g = np.random.default_rng(seed); m = Mesh(); nr = len(rows); K = np.zeros((nr, cols + 1, 2))
    for i, (z, a0, a1) in enumerate(rows):
        for j in range(cols + 1): K[i, j] = [a0 + (a1 - a0) * j / cols, z + (top[j] if i == 0 else bottom[j] if i == nr - 1 else 0)]
    R = np.array([[radius(*K[i, j]) + (g.uniform(-rough, rough) if 0 < i < nr - 1 and 0 < j < cols else 0) for j in range(cols + 1)] for i in range(nr)])
    P = np.array([[polar(R[i, j], *K[i, j]) for j in range(cols + 1)] for i in range(nr)]); U = np.stack([np.radians(K[..., 0]) * R.mean(), K[..., 1]], -1)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = unit(np.cross(du, dv)); ch = m.chart()
    for i in range(nr - 1):
        for j in range(cols):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for t in ((0, 1, 2), (0, 2, 3)): m.face([P[q[k]] for k in t], mat, [N[q[k]] for k in t], [U[q[k]] for k in t], [False] * 3, ch, seed=7)
    loop = [(0, j) for j in range(cols + 1)] + [(i, cols) for i in range(1, nr)] + [(nr - 1, j) for j in range(cols - 1, -1, -1)] + [(i, 0) for i in range(nr - 2, 0, -1)]
    mid = U.reshape(-1, 2).mean(0); L = [np.array(U[q]) for q in loop]; n = len(L); inn = []
    for i in range(n):
        a, b, c_ = L[i - 1], L[i], L[(i + 1) % n]; e1, e2 = unit(b - a), unit(c_ - b); q1, q2 = np.array([-e1[1], e1[0]]), np.array([-e2[1], e2[0]]); v = unit(q1 + q2); inn.append(b + v * rim / max(.55, v @ q1))
    def at(u, h): a = np.degrees(u[0] / R.mean()); return polar(radius(a, u[1]) + h, a, u[1])
    s = 0; ct, cw = m.chart(), m.chart()
    for i in range(n):
        k = (i + 1) % n; w = np.linalg.norm(L[k] - L[i]); a, b, c_, d = at(L[i], high), at(L[k], high), at(inn[k], high), at(inn[i], high); e, f_ = at(L[i], -thick), at(L[k], -thick)
        m.face([a, b, c_, d], 'gold', None, [[s, 0], [s + w, 0], [s + w, rim], [s, rim]], [True, False, True, False], ct, seed=1)
        m.face([b, a, e, f_], 'gold', None, [[s + w, 0], [s, 0], [s, -high - thick], [s + w, -high - thick]], [True, False, False, False], cw, seed=2); s += w
        g1, g2 = at(inn[i], -.03), at(inn[k], -.03); m.face([d, c_, g2, g1], 'gold', None, [[s - w, rim], [s, rim], [s, rim + .05], [s - w, rim + .05]], [True, False, False, False], ct, seed=1)
    return m
def band(r0, r1, z, h, t=.05, n=14, a0=0, a1=360):
    # a flat metal band with cut edges
    m = lathe([(r0 - .06, 0), (r0 + t * .6, 0), (r0 + t, h * .14), (r1 + t, h * .86), (r1 + t * .6, h), (r1 - .06, h)], n, 'gold'); o = Mesh(); o.add(m, t=[0, 0, z]); return o
def gear(r, teeth, h):
    m = Mesh(); w = np.pi / teeth
    for i in range(teeth):
        a = 2 * np.pi * i / teeth; p = lambda q, b, z: np.array([q * np.cos(a + b), q * np.sin(a + b), z]); o = [(r * .8, -w), (r * .8, -w * .5), (r, -w * .36), (r, w * .36), (r * .8, w * .5), (r * .8, w)]
        T = [p(q, b, h) for q, b in o]; B = [p(q, b, 0) for q, b in o]; m.face([np.array([0, 0, h])] + T, 'gold', hard=[False] + [True] * 5 + [False], seed=3)
        for k in range(5): m.face([B[k], B[k + 1], T[k + 1], T[k]], 'gold', seed=4)
    m.add(lathe([(r * .5, 0), (r * .5, h * 1.35), (r * .3, h * 1.9), (0, h * 1.9)], 8, 'gold')); return m
stud = lathe([(.05, 0), (.045, .022), (.022, .038), (0, .042)], 6, 'gold')
W = 1.02
class Side(Mesh):  # both arms number their charts together, so that what they share is painted once
    count = 0
    def chart(s): Side.count += 1; return Side.count - 1
class Same(dict):  # keeps those numbers
    def setdefault(s, k, v=None): return k
def fist():
    b = Mesh()
    b.add(block((.52, .80, .60), .17, 'scale'), t=[-.05, 0, W + .30])                                                # the palm
    rh = lambda a, z: .335 + .05 * np.cos(np.radians(a))
    b.add(plate([(-.02, -62, 62), (.14, -72, 70), (.32, -76, 76), (.46, -74, 74)], 6, lambda a, z: .30 / max(.62, np.cos(np.radians(a))) * 1.08, [.03, -.03, .04, -.01, .03, -.02, .02], [-.05, .05, -.01, .06, .0, .05, -.04], .05, .03, .08, seed=3), t=[.03, 0, W])
    b.add(spindle(.135, .27, .27, 6, 8), out_(-4, -88), [.36, -.05, W + .21])                                         # its gem
    nut = lathe([(.07, 0), (.095, .05), (.085, .12), (.04, .18), (0, .19)], 6, 'gold', smooth=False)
    for i in range(4):
        y = -.315 + .21 * i; g = 1.0 - .05 * abs(i - 1.7)
        b.add(nut, out_(0, 48), [.27, y, W + .47], share=SH.setdefault('nut', {}))                                   # knuckles
        b.add(block((.21, .195, .36 * g), .06, seed=i), rot([0, 1, 0], 16), [.20, y, W + .66])
        b.add(block((.47, .195, .20), .06, seed=i + 5), rot([0, 1, 0], -5), [-.10, y, W + .79 * g + .02])            # the long stones across the front
        b.add(block((.18, .19, .34 * g), .055, seed=i + 9), rot([0, 1, 0], 4), [-.36, y, W + .57])                   # the tips, curled in
    b.add(block((.27, .22, .40), .06, seed=20), rot([1, 0, 0], -20), [-.06, .45, W + .30]); b.add(block((.36, .21, .23), .06, seed=21), rot([0, 1, 0], 26), [-.23, .49, W + .60])  # the thumb
    b.add(lathe([(.07, -.05), (.085, 0), (.07, .05)], 6, 'gold'), t=[-.10, .47, W + .47])
    return b
def arm(kind):
    # kind 'big': her right arm, the crystals tower over the elbow; 'small': her left, they hang under the forearm
    f, h, u = Side(), Side(), Side(); big = kind == 'big'
    f.add(lathe([(.27, -.12), (.38, -.02), (.40, .30), (.385, .7), (.33, 1.0)], 12, 'scale'), share=SH.setdefault('core', {}))
    for z, r, hh in ((.0, .43, .19), (.72, .405, .15)): f.add(band(r, r - .008, z, hh), share=SH.setdefault('band%.1f' % z, {}))
    for z, r in ((.095, .478), (.795, .45)):
        for a in (92, 140, 188, 236): f.add(stud, out_(a), polar(r, a, z), share=SH.setdefault('stud', {}))
    # the big plate: past the elbow in rough spikes, wide, cut away in front so that the pipes show
    rad = lambda a, z: .495 + .05 * np.cos(np.radians(a)) - .05 * z + (.05 if z < -.05 else 0)
    rows = [(-.10, -92, 40), (.06, -98, 66), (.20, -96, 70), (.31, -92, 38), (.56, -88, 34), (.68, -86, 52), (.80, -80, 50)]
    f.add(plate(rows, 7, rad, [.05, -.14, -.05, -.24, -.10, -.19, -.02, .03], [-.04, .03, -.03, .05, .0, .05, -.01, -.03], seed=1), share=SH.setdefault('plate', {}))
    # pipes in the notch
    for k, a in enumerate((56, 74, 92)): f.add(tube([polar(.43, a, .16), polar(.48, a + 1, .26), polar(.455, a + (9 if k != 1 else -8), .42), polar(.47, a + 2, .60), polar(.43, a, .74)], .034, 5, 'copper' if k != 1 else 'steel'), share=SH.setdefault('pipe%d' % k, {}))
    # gears at the wrist
    f.add(gear(.165, 9, .055), out_(46), polar(.47, 46, .75), share=SH.setdefault('gear', {})); f.add(gear(.12, 9, .05), out_(-74), polar(.44, -74, .80), share=SH.setdefault('gear2', {}))
    if big:
        for a, z, lean, r, up, dn, s in ((-22, .16, -64, .25, .86, .40, 1), (-66, .20, -44, .17, .54, .28, 2), (24, .22, -70, .125, .42, .30, 3), (-42, .34, -36, .095, .30, .18, 4)):
            f.add(spindle(r, up, dn, 6, s), out_(a, lean), polar(.53, a, z))
        f.add(spindle(.14, .27, .27, 6, 5), out_(-18, -88), polar(.49, -18, .57))                  # the gem set in the plate
        wires = [[(.52, 34, .02), (.66, 14, .10), (.70, 2, .26), (.62, 16, .40), (.60, 30, .52), (.52, 42, .70)], [(.54, 8, .30), (.68, -30, .40), (.72, -64, .46), (.66, -58, .60), (.60, -20, .66), (.52, 34, .72)]]
    else:
        for a, z, lean, r, up, dn, s in ((-34, .28, -16, .165, .50, .22, 1), (-54, .56, 6, .17, .52, .22, 2), (-8, .46, -8, .10, .30, .15, 3)):
            f.add(spindle(r, up, dn, 6, s), out_(a, lean), polar(.52, a, z))
        wires = [[(.52, -20, .0), (.70, -26, -.08), (.76, -34, .04), (.70, -40, .16), (.52, -44, .18)], [(.50, 30, .74), (.68, 8, .70), (.74, -10, .80), (.62, -24, .92), (.42, -30, .96)]]
    for w in wires:
        q = np.array([polar(*v) for v in w]); t = np.linspace(0, len(q) - 1, 9); i = np.clip(t.astype(int), 0, len(q) - 2); fr = (t - i)[:, None]; a_, b_ = q[np.maximum(i - 1, 0)], q[np.minimum(i + 2, len(q) - 1)]  # a smooth line through the points
        sm = .5 * (2 * q[i] + (q[i + 1] - a_) * fr + (2 * a_ - 5 * q[i] + 4 * q[i + 1] - b_) * fr ** 2 + (3 * q[i] - a_ - 3 * q[i + 1] + b_) * fr ** 3); f.add(tube(sm, .036, 5, 'copper'))
        for e, d in ((sm[0], sm[1] - sm[0]), (sm[-1], sm[-2] - sm[-1])):
            z_ = unit(d); x_ = unit(np.cross(z_, [.3, .9, .1])); f.add(lathe([(.055, -.03), (.055, .06), (.035, .075)], 6, 'gold'), np.stack([x_, np.cross(z_, x_), z_], 1), e, share=SH.setdefault('cap', {}))
    if 'fist' not in SH: SH['fist'] = fist()
    h.add(SH['fist'], share=SH.setdefault('hand', {}))
    f.add(lathe([(.33, .94), (.35, 1.0), (.35, 1.14)], 12, 'scale'), share=SH.setdefault('wrist', {}))
    # ---- the strap on the upper arm, in the upper arm's frame (z down to the elbow) ----
    s = Mesh(); s.add(lathe([(.40, 0), (.435, .01), (.425, .14), (.38, .15)], 12, 'leather'))
    for yy in (-.085, .085): s.add(box((.03, .035, .19), 'gold'), t=[.435, yy, -.02])
    for zz in (-.025, .145): s.add(box((.03, .20, .03), 'gold'), t=[.435, 0, zz])
    u.add(s, share=SH.setdefault('strap', {})); return f, h, u
# ---- onto the arms: her left (x < 0) as it is, her right mirrored ----
Sh, El, Wr = np.array([-.73, -.25, 5.89]), np.array([-1.34, -.24, 5.06]), np.array([-1.94, -.03, 4.26])
def frame(a, b):
    z = unit(b - a); y = unit(np.array([0, 1.0, 0]) - z * z[1]); R = np.stack([np.cross(y, z), y, z], 1)
    if R[0, 0] > 0: raise SystemExit('the back of the hand points in')
    return R
BONES = dict(arm_1=(13, 14), arm_2=(18, 19), arm_3=(30, 31)); m = Mesh(); SH = {}; F1, F2 = frame(Sh, El), frame(El, Wr)
def put(o, bone, right, R, t):
    a = len(m.faces); m.add(o, R, t, share=Same())
    for q in m.faces[a:]:
        q['bone'] = BONES[bone][right] if isinstance(bone, str) else [BONES[b][right] for b in q['ends']]
        if right:
            for key in ('p', 'n'): q[key] = (q[key] * [-1, 1, 1])[::-1]
            q['uv'], v = q['uv'][::-1], list(q['hard'])[::-1]; q['hard'] = v[1:] + v[:1]
            if isinstance(q['bone'], list): q['bone'] = q['bone'][::-1]
arms = {}
def side(kind, right):
    # charts that both arms have are painted once: the second arm's copies point at the first one's
    f, h, u = arm(kind)
    if kind == 'big':  # the hose from the strap to the plate: it hangs on both parts of the arm
        p0, p1 = Sh + (El - Sh) * .42 + F1 @ np.array([.42, .16, .07]), El + F2 @ polar(.52, 52, .04); up = F1[:, 0] * .30
        q = [p0, p0 + up * .8 + (p1 - p0) * .05, p0 + up * 1.25 + (p1 - p0) * .35, p0 + up * 1.05 + (p1 - p0) * .7, p1 + F2[:, 0] * .12, p1]; hose = tube(q, .05, 6, 'copper')
        for e in hose.faces: e['ends'] = ['arm_1' if np.argmin([np.linalg.norm(v - w) for w in q]) < 3 else 'arm_2' for v in e['p']]
        o = Side(); o.add(hose); put(o, ('ends',), right, np.eye(3), np.zeros(3))
    for o, bone, R, t in ((f, 'arm_2', F2, El), (h, 'arm_3', F2, El), (u, 'arm_1', F1, Sh + (El - Sh) * .42)): put(o, bone, right, R, t)
side('big', 1); side('small', 0)
print('charts', Side.count, 'tris both', m.tris())
k = pack(m, SIZE, 2 if SIZE < 512 else 3, {'crystal': 1.0, 'scale': .8, 'copper': .8, 'gold': 1.0, 'bark': 1.2, 'leather': 1.0, 'steel': .8})
p = Paint(m, SIZE, 2.6, 1.0); p.crystal(); p.gold(); p.copper(); p.steel(); p.scale(); p.bark(); p.leather(); p.finish(out + '/gauntlet')
print('texels a unit %.0f' % k, 'verts, tris', save(m, out + '/gauntlet.json', SIZE), 'filled %.2f' % p.on.mean(), '%.0f s' % (time.time() - t0))

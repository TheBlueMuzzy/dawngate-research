# Beryl's crystal gauntlets, on the bones of Renzo's arms: mayapy gauntlet.py <out folder> [draft]
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True); t0 = time.time(); SIZE = 256 if 'draft' in sys.argv else 512
# in the arm's own frame: z from the elbow (0) down to the wrist (1.02) and the fist, x to the back of the hand, y forward (the thumb's side)
polar = lambda r, a, z: np.array([r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z])
out_ = lambda a, lean=0: rot([0, 0, 1], a) @ rot([0, 1, 0], 90 - lean)  # z points away from the arm; lean: towards the fist, minus: the elbow
def spindle(r, up, down, n=6, seed=0, mat='crystal'):
    # a grown crystal, cut like the pillar's: rings of slanted planes, each ring turned against the last and every plane a
    # little off, so that the facets run into each other; the point sits off the middle. z = 0 is where it breaks out
    g = np.random.default_rng(seed + 40); pl = []; off = g.uniform(-.22, .22, 2) * r
    def ring(k, z, q, lean, turn, wob=.10):
        for i in range(k):
            a = 2 * np.pi * (i + turn) / k + g.uniform(-.2, .2); l = np.radians(lean + g.uniform(-5, 5)); d = np.array([np.cos(a) * np.cos(l), np.sin(a) * np.cos(l), np.sin(l)])
            c0 = np.array([off[0] * max(z, 0) / up, off[1] * max(z, 0) / up, z]); pl.append((d, d @ (c0 + np.array([np.cos(a), np.sin(a), 0]) * q * r * (1 + g.uniform(-wob, wob)))))
    tip = np.degrees(np.arctan2(.62 * r, .34 * up))
    ring(n - 1, -down * .5, .74, -np.degrees(np.arctan2(.6 * r, down)), .1); ring(n, up * .12, 1.0, -4, .45); ring(n - 1, up * .5, .93, 7, .1)
    ring(n - 1, up * .74, .62, tip * .62, .55); ring(4, up * .86, .36, tip, .2)
    return polytope(pl + [(np.array([0, 0, -1.0]), down)], mat)
def block(size, bevel, mat='crystal', seed=0):
    # a cut stone: a box with every edge planed off
    g = np.random.default_rng(seed); s = np.asarray(size) / 2; pl = []
    for i in range(3):
        for e in (-1, 1): v = np.zeros(3); v[i] = e; pl.append((v, s[i]))
    for i in range(3):
        for a in (-1, 1):
            for b in (-1, 1): v = np.zeros(3); j, k = (i + 1) % 3, (i + 2) % 3; v[j], v[k] = a, b; pl.append((v, (s[j] + s[k] - bevel * g.uniform(.8, 1.25)) / np.sqrt(2)))
    return polytope(pl, mat)
def finger(length, r):
    # a six-sided metal plate around one finger bone, from z = 0 to its length, the ends cut
    pl = [(np.array([np.cos(a), np.sin(a), 0]), r * (1.0 if k % 3 else 1.02)) for k, a in enumerate(np.radians(np.arange(0, 360, 60)))]
    pl += [(np.array([np.cos(a), np.sin(a), s * 1.3]), (r * .80 + (length * 1.3 if s > 0 else 0)) / 1.0) for a in np.radians(np.arange(0, 360, 60)) for s in (1, -1)]
    pl = [(n, d / np.linalg.norm(n)) for n, d in pl]; return polytope(pl + [(np.array([0, 0, 1.0]), length), (np.array([0, 0, -1.0]), 0)], 'teal')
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
    b.add(block((.56, .84, .70), .15, 'scale'), t=[-.02, 0, W + .33])                                                # the palm
    rh = lambda a, z: .335 + .05 * np.cos(np.radians(a))
    b.add(plate([(-.02, -62, 62), (.14, -72, 70), (.32, -76, 76), (.46, -74, 74)], 6, lambda a, z: .30 / max(.62, np.cos(np.radians(a))) * 1.08, [.03, -.03, .04, -.01, .03, -.02, .02], [-.05, .05, -.01, .06, .0, .05, -.04], .05, .03, .08, seed=3), t=[.03, 0, W])
    b.add(spindle(.135, .27, .27, 6, 8), out_(-4, -88), [.36, -.05, W + .21])                                         # its gem
    nut = lathe([(.06, 0), (.092, .05), (.085, .12), (.04, .175), (0, .185)], 6, 'gold', smooth=False)
    ball = lathe([(0, -.085), (.06, -.06), (.085, 0), (.06, .06), (0, .085)], 8, 'teal')
    for i in range(4):
        y = -.315 + .21 * i; g = (.90, 1.0, 1.0, .94)[i]; lean = rot([0, 1, 0], 24)
        b.add(nut, out_(0, 50), [.30, y, W + .42], share=SH.setdefault('nut', {}))                                   # knuckles
        b.add(finger(.56 * g, .098), lean @ rot([0, 1, 0], -90), [.33, y, W + .60], share=SH.setdefault('fing', {}))  # from the knuckle across the front
        b.add(ball, rot([1, 0, 0], 90), [.33 - .60 * g * np.cos(np.radians(24)), y, W + .60 + .60 * g * np.sin(np.radians(24)) - .02], share=SH.setdefault('ball', {}))
        b.add(finger(.25, .088), rot([0, 1, 0], 180 + 10), [-.25 * g - .02, y, W + .77], share=SH.setdefault('tip', {}))   # the tip, curled into the palm
    b.add(finger(.34, .115), rot([1, 0, 0], -16), [-.04, .47, W + .13]); b.add(ball, rot([0, 1, 0], 90) * 1.1, [-.05, .55, W + .53], share=SH.setdefault('ball', {}))  # the thumb
    b.add(finger(.33, .108), rot([0, 1, 0], -58) @ rot([1, 0, 0], 12), [-.07, .54, W + .58])
    return b
def arm(kind):
    # kind 'big': her right arm, the crystals tower over the elbow; 'small': her left, they hang under the forearm
    f, h, u = Side(), Side(), Side(); big = kind == 'big'
    f.add(lathe([(.30, .13), (.37, .16), (.395, .40), (.385, .7), (.33, 1.0)], 12, 'scale'), share=SH.setdefault('core', {}))
    for z, r, hh in ((.17, .415, .16), (.74, .405, .14)): f.add(band(r, r - .008, z, hh), share=SH.setdefault('band%.1f' % z, {}))
    for z, r in ((.25, .465), (.81, .45)):
        for a in (92, 140, 188, 236): f.add(stud, out_(a), polar(r, a, z), share=SH.setdefault('stud', {}))
    # the big plate: past the elbow in rough spikes, wide, cut away in front so that the pipes show
    rad = lambda a, z: .495 + .05 * np.cos(np.radians(a)) - .05 * z
    rows = [(.13, -84, 38), (.21, -92, 64), (.33, -94, 68), (.42, -90, 38), (.60, -88, 34), (.71, -86, 52), (.82, -80, 50)]
    f.add(plate(rows, 7, rad, [.05, .0, .04, -.05, .02, -.03, .03, .05], [-.04, .03, -.03, .05, .0, .05, -.01, -.03], seed=1), share=SH.setdefault('plate', {}))
    # pipes in the notch
    for k, a in enumerate((56, 74, 92)): f.add(tube([polar(.43, a, .28), polar(.48, a + 1, .36), polar(.455, a + (9 if k != 1 else -8), .49), polar(.47, a + 2, .60), polar(.43, a, .74)], .034, 5, 'copper' if k != 1 else 'steel'), share=SH.setdefault('pipe%d' % k, {}))
    # gears at the wrist
    f.add(gear(.165, 9, .055), out_(46), polar(.47, 46, .75), share=SH.setdefault('gear', {})); f.add(gear(.12, 9, .05), out_(-74), polar(.44, -74, .80), share=SH.setdefault('gear2', {}))
    if big:
        for a, z, lean, r, up, dn, s in ((-22, .42, -44, .22, .74, .30, 1), (-62, .40, -32, .15, .48, .22, 2), (20, .40, -48, .11, .36, .22, 3), (-42, .54, -26, .085, .28, .16, 4)):
            f.add(spindle(r, up, dn, 6, s), out_(a, lean), polar(.53, a, z))
        f.add(spindle(.115, .20, .20, 6, 5), out_(2, -88), polar(.50, 2, .64))                  # the gem set in the plate
        wires = [[(.52, 40, .22), (.66, 34, .26), (.68, 26, .38), (.62, 26, .50), (.60, 34, .60), (.52, 42, .70)], [(.54, -2, .30), (.70, -34, .58), (.72, -64, .56), (.66, -58, .60), (.60, -20, .66), (.52, 34, .72)]]
    else:
        for a, z, lean, r, up, dn, s in ((-34, .36, -16, .165, .50, .22, 1), (-54, .56, 6, .17, .52, .22, 2), (-8, .46, -8, .10, .30, .15, 3)):
            f.add(spindle(r, up, dn, 6, s), out_(a, lean), polar(.52, a, z))
        wires = [[(.52, -14, .22), (.68, -20, .18), (.76, -28, .24), (.70, -34, .34), (.52, -38, .38)], [(.50, 30, .74), (.68, 8, .70), (.74, -10, .80), (.62, -24, .92), (.42, -30, .96)]]
    for w in wires:
        q = np.array([polar(*v) for v in w]); t = np.linspace(0, len(q) - 1, 9); i = np.clip(t.astype(int), 0, len(q) - 2); fr = (t - i)[:, None]; a_, b_ = q[np.maximum(i - 1, 0)], q[np.minimum(i + 2, len(q) - 1)]  # a smooth line through the points
        sm = .5 * (2 * q[i] + (q[i + 1] - a_) * fr + (2 * a_ - 5 * q[i] + 4 * q[i + 1] - b_) * fr ** 2 + (3 * q[i] - a_ - 3 * q[i + 1] + b_) * fr ** 3); f.add(tube(sm, .036, 5, 'copper'))
        for e, d in ((sm[0], sm[1] - sm[0]), (sm[-1], sm[-2] - sm[-1])):
            z_ = unit(d); x_ = unit(np.cross(z_, [.3, .9, .1])); f.add(lathe([(.055, -.03), (.055, .06), (.035, .075)], 6, 'gold'), np.stack([x_, np.cross(z_, x_), z_], 1), e, share=SH.setdefault('cap', {}))
    if 'fist' not in SH: SH['fist'] = fist()
    h.add(SH['fist'], share=SH.setdefault('hand', {}))
    f.add(lathe([(.33, .94), (.35, 1.0), (.35, 1.14)], 12, 'scale'), share=SH.setdefault('wrist', {}))
    # ---- the strap on the upper arm, in the upper arm's frame (z down to the elbow) ----
    s = Mesh(); s.add(lathe([(.33, 0), (.365, .01), (.365, .14), (.33, .15)], 12, 'leather'))
    for yy in (-.085, .085): s.add(box((.03, .035, .19), 'gold'), t=[.365, yy, -.02])
    for zz in (-.025, .145): s.add(box((.03, .20, .03), 'gold'), t=[.365, 0, zz])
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
        p0, p1 = Sh + (El - Sh) * .36 + F1 @ np.array([.35, .14, .07]), El + F2 @ polar(.50, 48, .22); up = F1[:, 0] * .30
        q = [p0, p0 + up * .8 + (p1 - p0) * .05, p0 + up * 1.25 + (p1 - p0) * .35, p0 + up * 1.05 + (p1 - p0) * .7, p1 + F2[:, 0] * .12, p1]; hose = tube(q, .05, 6, 'copper')
        for e in hose.faces: e['ends'] = ['arm_1' if np.argmin([np.linalg.norm(v - w) for w in q]) < 3 else 'arm_2' for v in e['p']]
        o = Side(); o.add(hose); put(o, ('ends',), right, np.eye(3), np.zeros(3))
    for o, bone, R, t in ((f, 'arm_2', F2, El), (h, 'arm_3', F2, El), (u, 'arm_1', F1, Sh + (El - Sh) * .36)): put(o, bone, right, R, t)
side('big', 1); side('small', 0)
print('charts', Side.count, 'tris both', m.tris())
k = pack(m, SIZE, 2 if SIZE < 512 else 3, {'crystal': 1.0, 'scale': .8, 'copper': .8, 'gold': 1.0, 'bark': 1.2, 'leather': 1.0, 'steel': .8, 'teal': 1.1})
p = Paint(m, SIZE, 2.6, 1.0); p.crystal(); p.teal(); p.gold(); p.copper(); p.steel(); p.scale(); p.bark(); p.leather(); p.finish(out + '/gauntlet')
print('texels a unit %.0f' % k, 'verts, tris', save(m, out + '/gauntlet.json', SIZE), 'filled %.2f' % p.on.mean(), '%.0f s' % (time.time() - t0))

# The foot of her neck, her collarbones and trapezius: cut from Maya's own female base body, placed by Muzzy's marks (her head itself is Mikella's, see body.py).
# Step 1 (mayapy head.py <work folder>): takes the base out of Maya's examples -> work/src/base_head.json
# Step 2 (build(), tone(), called by body.py)
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# a point on the base head (across, height; centimetres) -> the same point on the render seen from the front (across, height; game units)
MIDDLE = [(149.5, 6.285), (151, 6.335), (152.5, 6.39), (153.4, 6.43), (154.2, 6.475), (155, 6.503), (156.3, 6.54), (157.2, 6.56), (158.1, 6.585), (161.9, 6.77), (163.5, 6.84), (165.4, 6.94), (167.8, 7.06), (170, 7.165), (172.9, 7.28), (148.3, 6.24), (145.5, 6.11), (141.7, 5.93)]
SIDE = [((2.2, 160.9), (.082, 6.735)), ((3.8, 161.2), (.147, 6.752)), ((5.3, 161.2), (.208, 6.765)), ((3.8, 160.0), (.147, 6.70)), ((3.8, 162.6), (.150, 6.81)), ((3.8, 163.7), (.155, 6.86)), ((5.5, 163.2), (.215, 6.85)),  # eye, brow
        ((1.8, 157.3), (.075, 6.575)), ((2.0, 158.4), (.078, 6.61)), ((2.5, 154.2), (.108, 6.47)),  # nose wing, corner of the mouth
        ((2.5, 150.3), (.110, 6.305)), ((4.2, 151.1), (.175, 6.35)), ((6.1, 152.5), (.235, 6.42)), ((6.5, 154), (.262, 6.49)), ((7.2, 156), (.285, 6.56)), ((7.8, 158), (.297, 6.63)),  # chin, jaw, cheekbone
        ((8.3, 160), (.305, 6.70)), ((8.6, 162), (.308, 6.78)), ((8.2, 164), (.305, 6.86)), ((8, 166), (.30, 6.95)), ((7.1, 168), (.275, 7.07)), ((5.2, 170), (.20, 7.16)),  # temple, skull
        ((5.6, 149), (.225, 6.26)), ((5.7, 148), (.228, 6.22)), ((7, 146), (.285, 6.15)), ((14, 143), (.58, 6.0)), ((14, 139), (.58, 5.86))]  # neck, shoulders
both = lambda L: [(a, b) for a, b in L] + [((-a[0], a[1]), (-b[0], b[1])) for a, b in L]


def spline(pairs, size=1.0, soft=1e-4):  # the smoothest sheet that carries every first point to its second one
    A = np.array([a for a, _ in pairs], float) / size; B = np.array([b for _, b in pairs], float); n = len(A)
    def U(a, b): r = ((a[:, None] - b[None]) ** 2).sum(2); return r * np.log(r + 1e-12)
    M = np.zeros((n + 3, n + 3)); M[:n, :n] = U(A, A) + soft * np.eye(n); M[:n, n:] = np.c_[np.ones(n), A]; M[n:, :n] = M[:n, n:].T
    w = np.linalg.solve(M, np.r_[B, np.zeros((3, 2))])
    return lambda q: U(np.asarray(q, float) / size, A) @ w[:n] + np.c_[np.ones(len(q)), np.asarray(q, float) / size] @ w[n:]


def build(work, chest):
    # -> triangles: dict(p, n, uv, mat). chest(x, z): how far forward her chest lies there, or None
    j = json.load(open(work + '/src/base_head.json')); V, F = np.array(j['v'], float), j['f']
    q = spline([((0, a), (0, b)) for a, b in MIDDLE] + both(SIDE), 10.0)(V[:, :2]); x, z = q[:, 0], q[:, 1]; y = .0427 * V[:, 2] - .0235
    y = y - .024 * np.exp(-(x / .10) ** 2) * ss(6.40, 6.47, z) * (1 - ss(6.60, 6.76, z)) * ss(.2, .35, y)              # nose and lips, against the side view
    x = x * (1 - .17 * ss(.07, .24, np.abs(x)) * ss(6.27, 6.33, z) * (1 - ss(6.38, 6.74, z)) * ss(-.12, .04, y))         # jaw, tapering to the chin
    y = np.where(y < 0, y * (1 - .40 * ss(6.18, 6.34, z) * (1 - ss(6.55, 6.80, z))), y)                                # nape
    z = z + .07 * np.exp(-((np.abs(x) - .30) / .15) ** 2) * (1 - ss(-.12, .06, y)) * (1 - ss(6.24, 6.36, z)) * ss(5.9, 6.05, z)  # trapezius
    for i in np.where((z < 6.15) & (y > 0) & (np.abs(x) < .62))[0]:                                                     # runs into the chest
        c = chest(x[i], min(z[i], 6.0))
        if c is not None: y[i] += (c + .004 - y[i]) * (1 - ss(5.99, 6.15, z[i]))
    k = np.maximum(ss(7.02, 7.14, z), (1 - ss(-.05, .08, y)) * ss(6.6, 6.75, z)); P = np.c_[x, y, z]; o = np.array([0, 0, 6.85]); P = P + (o - P) * (.05 * k)[:, None]  # skull, well inside the hair
    N = np.zeros_like(P); T = []
    for f in F:
        for i in range(1, len(f) - 1):
            t = [f[0], f[i], f[i + 1]]; n = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]); T.append(t); N[t] += n
    N = unit(N)
    if ((P - [0, 0, 6.8]) * N).sum(1)[P[:, 2] > 6.7].mean() < 0: N = -N; T = [t[::-1] for t in T]
    out = []
    for t in T:
        p = P[t]; c = p.mean(0)
        if p[:, 2].max() < 5.95 or abs(c[0]) > .70: continue
        a = np.arctan2(p[:, 0], p[:, 1] + .02); n = N[t]; mid = abs(np.arctan2(c[0], c[1] + .02)); down = unit(n.sum(0))[2]
        if c[2] < 6.30 and (down > -.75 or c[1] < .2) or c[2] < 6.42 and c[1] < .06: mat = 'neck'
        elif mid < 1.45 and c[2] < 7.10: mat = 'face'
        else: mat = 'brow'
        if mat != 'face' and np.ptp(a) > np.pi: a = np.where(a < 0, a + 2 * np.pi, a)
        r = np.hypot(p[:, 0], p[:, 1] + .02); uv = np.c_[-a * (.30 if mat != 'neck' else .27), p[:, 2] - (.75 * np.maximum(r - .25, 0) if mat == 'neck' else 0) + (.6 * np.minimum(r - .30, 0) if mat == 'face' and c[2] < 6.36 else 0)]
        out.append(dict(p=p, n=n, uv=uv, mat=mat))
    return out


# ---- her head itself: Mikella's loops, moved onto Muzzy's turnaround (work/headturn.png), measured on its wireframe ----
# game units: across (0 = middle), forward, height. Mikella's are after scaling 1.15 with her chin at 6.30.
PROFILE = [((.284, 7.098), (.22, 7.19)), ((.367, 7.093), (.33, 7.14)), ((.074, 7.07), (0, 7.21)), ((-.025, 6.997), (-.18, 7.10)), ((-.064, 6.898), (-.29, 6.95)), ((-.078, 6.833), (-.32, 6.86)), ((-.234, 6.694), (-.29, 6.66)), ((-.117, 6.475), (-.23, 6.49)), ((-.097, 6.335), (-.24, 6.33)),
           ((.443, 6.95), (.449, 6.95)), ((.468, 6.85), (.449, 6.85)), ((.468, 6.754), (.432, 6.76)), ((.537, 6.593), (.517, 6.593)), ((.466, 6.554), (.445, 6.559)), ((.475, 6.494), (.463, 6.504)), ((.458, 6.467), (.440, 6.475)), ((.460, 6.431), (.449, 6.444)),
           ((.432, 6.401), (.409, 6.401)), ((.426, 6.359), (.418, 6.359)), ((.383, 6.300), (.376, 6.304)), ((.199, 6.315), (.205, 6.304)), ((.172, 6.26), (.146, 6.26))]  # middle line (forward, height)
FRONT = [((.133, 6.756), (.157, 6.756), .37), ((.071, 6.747), (.084, 6.747), None), ((.203, 6.764), (.232, 6.763), .30), ((.133, 6.800), (.157, 6.782), None), ((.133, 6.705), (.157, 6.727), None), ((.062, 6.79), (.055, 6.80), None), ((.199, 6.852), (.222, 6.862), None),  # eye, brow
         ((.067, 6.593), (.075, 6.583), .416), ((.093, 6.48), (.120, 6.475), .374), ((.071, 6.438), (.090, 6.418), None),  # nose wing, corner of the mouth, lower lip
         ((.287, 6.846), (.322, 6.85), None), ((.27, 6.997), (.30, 7.0), None), ((.24, 7.07), (.255, 7.10), None), ((.268, 6.648), (.294, 6.648), None), ((.242, 6.543), (.275, 6.543), None), ((.209, 6.464), (.255, 6.464), None), ((.176, 6.398), (.222, 6.398), None), ((.124, 6.346), (.170, 6.346), None), ((.071, 6.306), (.104, 6.313), None),  # temple, cheekbone, jaw, chin
         ((.19, 6.24), (.222, 6.24), None), ((.19, 6.12), (.232, 6.12), None)]  # neck. (across, height), (across, height), forward where the side view shows it
EAR = [((.33, .02, 6.76), (.383, -.04, 6.825)), ((.26, .06, 6.537), (.29, .02, 6.563)), ((.28, .09, 6.68), (.305, .034, 6.70)), ((.32, -.045, 6.66), (.36, -.11, 6.68))]
K, CHIN_ROW = 175.8, 422.0  # the turnaround's pixels a unit, its row at height 6.30


def onto_turn(P):  # P: Mikella's points -> the function that carries any point of her head onto the turnaround
    A, B = [], []; back = lambda y: y - .05 * np.clip((.42 - y) / .33, 0, 1)
    def pair(k, d): A.append(P[k]); B.append(P[k] + d)
    mid = np.where(np.abs(P[:, 0]) < .012)[0]
    for (y, z), (y2, z2) in PROFILE: k = mid[np.hypot(P[mid, 1] - y, P[mid, 2] - z).argmin()]; pair(k, np.array([0, y2 - y, z2 - z])); A[-1] = A[-1] * [0, 1, 1]; B[-1] = B[-1] * [0, 1, 1]
    fr = np.where((P[:, 0] > .01) & (P[:, 1] > -.02))[0]
    for (x, z), (x2, z2), y2 in FRONT:
        d = np.hypot(P[fr, 0] - x, P[fr, 2] - z); near = fr[d < d.min() + .012]; k = near[P[near, 1].argmax()]; pair(k, np.array([x2 - x, (y2 if y2 is not None else back(P[k, 1])) - P[k, 1], z2 - z]))
    rt = np.where(P[:, 0] > .2)[0]
    for a, b in EAR: k = rt[np.linalg.norm(P[rt] - a, axis=1).argmin()]; pair(k, np.array(b) - a)
    A, B = np.array(A), np.array(B); s = A[:, 0] > .005; A = np.r_[A, A[s] * [-1, 1, 1]]; B = np.r_[B, B[s] * [-1, 1, 1]]; keep = np.unique(np.round(A, 4), axis=0, return_index=True)[1]; A, B = A[keep], B[keep]; n = len(A)
    far = lambda a: np.linalg.norm(a[:, None] - A[None], axis=2); M = np.zeros((n + 4, n + 4)); M[:n, :n] = far(A) - .004 * np.eye(n); M[:n, n:] = np.c_[np.ones(n), A]; M[n:, :n] = M[:n, n:].T; w = np.linalg.solve(M, np.r_[B - A, np.zeros((4, 3))])
    def f(q): q = np.atleast_2d(q); return q + far(q) @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]
    e = np.linalg.norm(f(A) - B, axis=1); print('head: %d matching points, off by %.4f on average, %.4f at worst' % (n, e.mean(), e.max())); return f


def turn_paint(work, views, P, N):
    # colour and trust of each place of her head from the turnaround: front, both three-quarter views, both sides. The angles in between are found by comparing with the front
    sharp = views.enlarged(work + '/headturn.png', (0, 0, 1344, 756)); row = lambda z, dz=0: (CHIN_ROW + dz - (z - 6.30) * K) * 3
    def look(cx, th, dz=0):  # th: how far she is turned; + shows her left side
        c, s = np.cos(th), np.sin(th); u = -P[:, 0] * c - P[:, 1] * s; face = N @ np.array([-s, c, 0]); return views.look_up(sharp, (cx + u * K) * 3, row(P[:, 2], dz)), face
    num = np.zeros((len(P), 3)); den = np.zeros(len(P)); a, fa = look(87.5, 0); w = np.clip((fa - .15) / .85, 0, 1) ** 3 * 1.6; num += a * w[:, None]; den += w; pick = np.random.default_rng(2).permutation(np.where((fa > .55) & (P[:, 2] > 6.36) & (P[:, 2] < 7.0))[0])[:4000]; P0, N0 = P, N
    for cx0, th0, wide in ((251.5, .50, .16), (1258, -.50, .16), (428.3, np.pi / 2, .02), (1083, -np.pi / 2, .02)):
        P, N = P0[pick], N0[pick]; best = (9,)
        if wide > .1:
            for step in (1, .33):
                cs, ts = (best[1], best[2]) if len(best) > 1 else (cx0, th0)
                for cx in cs + np.arange(-5, 6) * 2 * step:
                    for th in ts + np.arange(-3, 4) * wide / 3 * step:
                        b, fb = look(cx, th); g = fb > .5
                        if g.sum() > 300: e = np.abs((b[g] - b[g].mean(0)) - (a[pick][g] - a[pick][g].mean(0))).mean(); best = min(best, (e, cx, th))
            cx, th = best[1:]
        else: cx, th = cx0, th0
        P, N = P0, N0; b, fb = look(cx, th); w = np.clip((fb - .30) / .70, 0, 1) ** 3; num += b * w[:, None]; den += w; print('  view at px %.0f, turned %.0f degrees' % (cx, np.degrees(th)), 'difference %.3f' % best[0] if len(best) > 1 else '')
    return np.clip(num / np.maximum(den, 1e-5)[:, None], 0, 1), np.clip(den / .05, 0, 1)


if __name__ == '__main__':
    import maya.standalone; maya.standalone.initialize()
    import maya.cmds as mc, maya.api.OpenMaya as om
    try: mc.file(os.environ.get('MAYA_LOCATION', 'C:/Program Files/Autodesk/Maya2027').replace('\\', '/') + '/Examples/Modeling/Sculpting_Base_Meshes/Bipeds/CharacterFemale.ma', open=True, force=True, prompt=False, executeScriptNodes=False)
    except RuntimeError as e: print('opened with a warning')
    sel = om.MSelectionList(); sel.add('womanShape'); me = om.MFnMesh(sel.getDagPath(0)); P = [[p.x, p.y, p.z] for p in me.getPoints(om.MSpace.kWorld)]; n, ids = me.getVertices(); F, k = [], 0
    for c in n: F.append(list(ids[k:k + c])); k += c
    F = [f for f in F if min(P[i][1] for i in f) > 137 and max(abs(P[i][0]) for i in f) < 18]; use = sorted({i for f in F for i in f}); to = {i: k for k, i in enumerate(use)}
    json.dump(dict(v=[P[i] for i in use], f=[[to[i] for i in f] for f in F]), open(sys.argv[1] + '/src/base_head.json', 'w')); print(len(use), 'points', len(F), 'faces', flush=True); os._exit(0)

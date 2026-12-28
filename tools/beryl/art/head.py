# Her head, neck and trapezius, one skin: Maya's own female base head, moved point by point onto Muzzy's render.
# Step 1 (mayapy head.py <work folder>): takes the base head out of Maya's examples -> work/src/base_head.json
# Step 2 (build() and face_picture(), called by body.py)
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
# her head (across, height) -> where the same feature lies on the render and on the cleaned-up sheet, both turned a hair
RENDER = [((0, 6.30), (0, 6.30)), ((0, 6.475), (.002, 6.475)), ((0, 6.56), (-.008, 6.558)), ((0, 6.77), (-.006, 6.77)), ((0, 7.0), (0, 7.0)), ((-.147, 6.752), (-.145, 6.752)), ((.147, 6.752), (.152, 6.752)), ((-.297, 6.63), (-.282, 6.63)), ((.297, 6.63), (.303, 6.63)), ((-.235, 6.42), (-.225, 6.42)), ((.235, 6.42), (.24, 6.42))]
SHEET_MID = [((0, 6.285), (0, 6.302)), ((0, 6.405), (0, 6.437)), ((0, 6.475), (0, 6.490)), ((0, 6.505), (0, 6.530)), ((0, 6.56), (0, 6.572)), ((0, 6.70), (0, 6.70)), ((0, 7.06), (0, 7.06))]
SHEET = [((.108, 6.47), (.120, 6.488)), ((.075, 6.575), (.075, 6.585)), ((.147, 6.752), (.153, 6.758)), ((.208, 6.765), (.225, 6.775)), ((.082, 6.735), (.088, 6.742)), ((.04, 6.80), (.035, 6.78)), ((.20, 6.865), (.215, 6.86)), ((.255, 6.845), (.26, 6.85)),
         ((.297, 6.63), (.275, 6.60)), ((.262, 6.49), (.235, 6.49)), ((.235, 6.42), (.200, 6.425)), ((.175, 6.35), (.140, 6.36))]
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
    z = z + .10 * np.exp(-((np.abs(x) - .30) / .13) ** 2) * (1 - ss(-.12, .06, y)) * (1 - ss(6.24, 6.36, z)) * ss(5.9, 6.05, z)  # trapezius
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


D, X0, Z1 = 400, -.40, 7.14  # the face picture: pixels a unit, its left edge, its top
def face_picture(work, views):
    # her face seen straight from the front, in the head's own places: the sheet's fine lines, the render's light and colour
    gx, gz = np.meshgrid(X0 + np.arange(320) / D, Z1 - np.arange(368) / D); q = np.c_[gx.ravel(), gz.ravel()]
    r = spline(RENDER)(q); s = spline(SHEET_MID + both(SHEET))(q); blur = views.blur
    ren = views.look_up(views.enlarged(work + '/target.png', (0, 0, 1344, 744)), (215 + r[:, 0] * 89) * 3, (722 - r[:, 1] * 89) * 3).reshape(gx.shape + (3,))
    sh = views.look_up(views.enlarged(work + '/cleaned.png', (440, 630, 850, 1116)), (644.45 + s[:, 0] * 220 - 440) * 3, (847.2 - (s[:, 1] - 6.6) * 220 - 630) * 3).reshape(gx.shape + (3,))
    lock = (gx > -.235) & (gx < -.075) & (gz > 6.875)  # the loose strand on her forehead is a real one: under it, the other side
    k = blur(lock * 1.0, 9)[..., None]; flip = lambda a: a[:, np.clip(int(round(-2 * X0 * D)) - np.arange(a.shape[1]), 0, a.shape[1] - 1)]
    ren, sh = ren * (1 - k) + flip(ren) * k, sh * (1 - k) + flip(sh) * k
    ok = inside(gx, gz); m = blur(ok, 21) + 1e-3; low = lambda a: np.stack([blur(a[..., c] * ok, 21) / m for c in range(3)], 2)
    a, b = low(ren), low(sh); a = .65 * a + .35 * flip(a)
    pic = np.clip(sh * np.clip(a / (b + .02), .3, 1.6), 0, 1); L = pic @ np.array([.3, .55, .15]); g = ok > .9
    pic = np.clip(pic * (.60 / np.median(L[g])) ** .75, 0, 1)
    return pic, np.median(pic[g & (gz > 6.55) & (np.abs(gx) > .08)], 0)


def inside(x, z):  # where that picture shows skin and not hair, goggles or backdrop
    lim = np.interp(z, [6.27, 6.32, 6.38, 6.45, 6.52, 6.63, 6.85, 7.0], [.04, .10, .145, .175, .20, .235, .235, .21]); return (1 - ss(-.06, .0, np.abs(x) - lim)) * (1 - ss(6.96, 7.01, z)) * ss(6.305, 6.345, z)


if __name__ == '__main__':
    import maya.standalone; maya.standalone.initialize()
    import maya.cmds as mc, maya.api.OpenMaya as om
    try: mc.file(os.environ.get('MAYA_LOCATION', 'C:/Program Files/Autodesk/Maya2027').replace('\\', '/') + '/Examples/Modeling/Sculpting_Base_Meshes/Bipeds/CharacterFemale.ma', open=True, force=True, prompt=False, executeScriptNodes=False)
    except RuntimeError as e: print('opened with a warning')
    sel = om.MSelectionList(); sel.add('womanShape'); me = om.MFnMesh(sel.getDagPath(0)); P = [[p.x, p.y, p.z] for p in me.getPoints(om.MSpace.kWorld)]; n, ids = me.getVertices(); F, k = [], 0
    for c in n: F.append(list(ids[k:k + c])); k += c
    F = [f for f in F if min(P[i][1] for i in f) > 137 and max(abs(P[i][0]) for i in f) < 18]; use = sorted({i for f in F for i in f}); to = {i: k for k, i in enumerate(use)}
    json.dump(dict(v=[P[i] for i in use], f=[[to[i] for i in f] for f in F]), open(sys.argv[1] + '/src/base_head.json', 'w')); print(len(use), 'points', len(F), 'faces', flush=True); os._exit(0)

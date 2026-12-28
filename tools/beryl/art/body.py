# Beryl herself, on Renzo's bones: mayapy body.py <work folder> <concept picture> [draft]
# Her skin is Renzo's own body reshaped, her head is Muzzy's turnaround, made from Mikella's loops (head.py); hair, clothes and gear are made here. A corner's 'src' is a place
# on the concept picture, so every part is painted from the same part of the picture; the rest is painted by brushes.
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
from PySide6.QtGui import QImage
work, concept = sys.argv[1:3]; SIZE = 512 if 'draft' in sys.argv else 1024 if 'half' in sys.argv else 2048; t0 = time.time(); from artkit import blur; g_ = np.random.default_rng(4)
def picture(path):
    q = QImage(path).convertToFormat(QImage.Format_RGB888); a = np.frombuffer(q.constBits(), np.uint8).reshape(q.height(), q.bytesPerLine())[:, :q.width() * 3]; return a.reshape(q.height(), q.width(), 3) / 255.0
def look_up(img, x, y):
    h, w = img.shape[:2]; x = np.clip(x - .5, 0, w - 1.001); y = np.clip(y - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]
    return (img[j, i] * (1 - a) + img[j, i + 1] * a) * (1 - b) + (img[j + 1, i] * (1 - a) + img[j + 1, i + 1] * a) * b
CON, REN, MIK = picture(concept), picture(work + '/src/sculptor_rgb.png'), picture(work + '/src/merchantprincess_rgb.png')
load = lambda f: {k: (v if k == 'bones' else np.array(v)) for k, v in json.load(open(work + '/src/' + f + '.json')).items()}
R, G = load('sculptor'), load('merchantprincess'); BI = {b: i for i, b in enumerate(R['bones'])}; NB = len(R['bones'])
full = np.zeros((len(R['P']), NB)); np.add.at(full, (np.arange(len(full))[:, None], R['J'].astype(int)), R['W'])  # every corner's hold on every bone
ip = lambda x, xs, ys: np.interp(x, xs, ys)
# ---- where things follow the bones ----
def near(ids):
    ids = np.unique(ids); P, W = R['P'][ids], full[ids]
    def f(q):
        d = np.linalg.norm(P - q, axis=1); k = np.argsort(d)[:6]; w = 1 / (d[k] + .02) ** 2; return (W[k] * w[:, None]).sum(0) / w.sum()
    return f
def only(**k): v = np.zeros(NB); [v.__setitem__(BI[b], w) for b, w in k.items()]; return lambda q: v
headb = [i for b, i in BI.items() if b.startswith(('head', 'jaw', 'eye', 'lid', 'earring'))]; armb = [i for b, i in BI.items() if b.startswith(('arm_2', 'arm_3', 'finger'))]
t_ = R['T'][R['G'] == 0]; hw, aw = full[:, headb].sum(1), full[:, armb].sum(1); trunk = near(t_[(hw[t_].max(1) < .5) & (aw[t_].max(1) < .3)]); robe = near(R['T'][R['G'] == 1]); feet = near(R['T'][(R['G'] == 4) | (R['G'] == 5)])
HEAD = only(head_2_C_1=1); HIPS = only(spine_1_C_1=1)
def leg(q):
    s = 'R' if q[0] > 0 else 'L'; v = np.zeros(NB); z = q[2]
    if z < 1.3: return feet(q)
    a = ss(4.15, 3.5, z) if False else float(np.clip((4.15 - z) / .65, 0, 1)); k = float(np.clip((2.68 - z) / .45, 0, 1)); v[BI['spine_1_C_1']] = 1 - a; v[BI['leg_1_%s_1' % s]] = a * (1 - k); v[BI['leg_2_%s_1' % s]] = a * k
    if z < 1.7: t = (1.7 - z) / .4; v = v * (1 - t) + feet(q) * t
    return v
# ---- shapes ----
m = Mesh()
def put(o, rig, R_=np.eye(3), t=(0, 0, 0), share=None, rigid=None):
    a = len(m.faces); m.add(o, R_, t, share)
    for f in m.faces[a:]: f['w'] = [rig(rigid)] * len(f['p']) if rigid is not None else [rig(p) for p in f['p']]
def grid(P, mat, src=None, closed=False, out=None, shade_seed=0, uvs=1.0):
    # a sheet of points (rows, columns), smooth; out: a place inside, so that the outside is known
    P = np.asarray(P, float); r, k = P.shape[:2]; o = Mesh(); ch = o.chart(); Q = np.concatenate([P, P[:, :1]], 1) if closed else P; kk = Q.shape[1]
    if closed: W_ = np.concatenate([P[:, -1:], P, P[:, :1]], 1); du = ((W_[:, 2:] - W_[:, :-2]) / 2); du = np.concatenate([du, du[:, :1]], 1)
    else: du = np.gradient(Q, axis=1)
    N = np.cross(du, np.gradient(Q, axis=0)); N = unit(N); c0 = Q.mean((0, 1)) if out is None else np.asarray(out, float)
    flip = np.sum(N * (Q - c0)) < 0; N = -N if flip else N
    ul = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).max(0))]; vl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]
    if mat == 'hair': src = [[[j / max(P.shape[1] - 1, 1), i / (r - 1), 0] for j in range(P.shape[1])] for i in range(r)]  # around, along
    if src is not None:
        src = np.asarray(src, float); src = src if src.shape[-1] == 3 else np.concatenate([src, np.ones(src.shape[:-1] + (1,))], -1)
        if closed: src = np.concatenate([src, src[:, :1]], 1)
    for i in range(r - 1):
        for j in range(kk - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; hard = [i == 0, not closed and j == kk - 2, i == r - 2, not closed and j == 0]
            for t in ((0, 1, 2), (0, 2, 3)):
                p = [Q[q[x]] for x in t]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-7: continue
                h = [hard[0], hard[1], False] if t[1] == 1 else [False, hard[2], hard[3]]; n = [N[q[x]] for x in t]; u = [[ul[q[x][1]] * uvs, vl[q[x][0]] * uvs] for x in t]; s_ = None if src is None else np.array([src[q[x]] for x in t])
                if flip: p, n, u = p[::-1], n[::-1], u[::-1]; h = [h[1], h[0], h[2]]; s_ = None if s_ is None else s_[::-1]
                o.face(p, mat, n, u, h, ch, seed=shade_seed); o.faces[-1]['src'] = s_
    return o
def mirror(o):
    k = Mesh(); k.charts = o.charts
    for f in o.faces: k.faces.append(dict(f, p=(f['p'] * [-1, 1, 1])[::-1], n=(f['n'] * [-1, 1, 1])[::-1], uv=f['uv'][::-1], hard=(lambda v: v[1:] + v[:1])(list(f['hard'])[::-1]), src=None if f.get('src') is None else f['src'][::-1]))
    return k
def both(o, rig, rigid=None): sh = {}; put(o, rig, share=sh, rigid=rigid); put(mirror(o), rig, share=sh, rigid=None if rigid is None else np.asarray(rigid) * [-1, 1, 1])
def back(o):  # the same sheet seen from behind
    k = Mesh(); k.charts = o.charts
    for f in o.faces: k.faces.append(dict(f, p=f['p'][::-1], n=-f['n'][::-1], uv=f['uv'][::-1], hard=(lambda v: v[1:] + v[:1])(list(f['hard'])[::-1]), src=None if f.get('src') is None else f['src'][::-1]))
    return k
def soup(D, use):  # triangles of a shipped body: places, normals, picture places, holds
    T = D['T'][use]; return [dict(p=D['P'][t].copy(), n=D['N'][t].copy(), uv=D['UV'][t] * 1024, w=None if D is not R else full[t]) for t in T]
def cut(tr, f):  # keep where f(place) > 0, cutting triangles along the line
    out = []
    for t in tr:
        s = [f(p) for p in t['p']]
        if min(s) >= 0: out.append(t); continue
        if max(s) <= 0: continue
        poly = []
        for i in range(3):
            j = (i + 1) % 3
            if s[i] >= 0: poly.append({k: t[k][i] for k in t if t[k] is not None})
            if (s[i] >= 0) != (s[j] >= 0): a = s[i] / (s[i] - s[j]); poly.append({k: t[k][i] * (1 - a) + t[k][j] * a for k in t if t[k] is not None})
        for i in range(1, len(poly) - 1): out.append({k: np.array([poly[0][k], poly[i][k], poly[i + 1][k]]) for k in poly[0]} | ({'w': None} if t['w'] is None else {}))
    return [t for t in out if np.linalg.norm(np.cross(t['p'][1] - t['p'][0], t['p'][2] - t['p'][0])) > 1e-6]
def lay(tr, mat, uv, chart, src=None, rig=None):
    for t in tr:
        m.face(t['p'], mat, [unit(n) for n in t['n']], np.array([uv(t, i) for i in range(3)]), [False] * 3, chart, seed=0); f = m.faces[-1]
        f['src'] = None if src is None else np.array([src(t, i) for i in range(3)], float); f['w'] = [rig(p) for p in t['p']] if rig else list(t['w'])
# ---- her trunk: Renzo's, waist in, bust out, neck slimmer ----
def shape(p):
    x, y, z = p; k = ip(z, [4.4, 4.7, 5.1, 5.6, 6.0], [1.10, .97, .95, 1, 1]); x = x * k
    if y > 0: y += .15 * np.exp(-((abs(x) - .30) / .25) ** 2 - ((z - 5.33) / .27) ** 2) * min(1, y / .3)
    return np.array([x, y, z])
raw = soup(R, R['G'] == 0); vh = hw[R['T'][R['G'] == 0]].max(1); raw = [t for t, h in zip(raw, vh) if h < .97 and t['p'][:, 2].min() < 6.45]
trk = [dict(t, p=np.array([shape(p) if abs(p[0]) < 1.0 else p for p in t['p']])) for t in raw]
TT = np.array([t['p'] for t in trk]); mid = TT.mean(1); TT = TT[(np.abs(mid[:, 0]) < 1.1)]
def skin(x, z, side=1):  # the surface of the trunk seen from the front (or the back): its y
    a, b, c_ = TT[:, 0][:, [0, 2]], TT[:, 1][:, [0, 2]], TT[:, 2][:, [0, 2]]; q = np.array([x, z]); d = (b[:, 0] - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c_[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    u = ((q[0] - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (q[1] - a[:, 1]) * (c_[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (q[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (q[0] - a[:, 0])) / d; k = (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1.001)
    if not k.any(): return None
    y = TT[k, 0, 1] + u[k] * (TT[k, 1, 1] - TT[k, 0, 1]) + v[k] * (TT[k, 2, 1] - TT[k, 0, 1]); return y.max() if side > 0 else y.min()
opening = lambda z: ip(z, [4.3, 5.36, 5.61, 5.87, 6.1, 6.4], [.32, .32, .35, .41, .46, .40]); neckline = lambda x: ip(abs(x), [0, .07, .35, .6], [5.65, 5.80, 5.92, 6.0])
py = lambda z: 505 - (z - 4.4) * 135; cx = lambda z: ip(z, [4.4, 5.1, 5.65, 6.0], [480, 482, 468, 466])
armhole = lambda p: (.84 + .30 * max(p[2] - 5.5, -.15)) - abs(p[0])
# skin: arms down into the gauntlets, neck and chest above the shirt
Lsh = np.array([-.73, -.25, 5.89]); Lel, Lwr = np.array([-1.34, -.24, 5.06]), np.array([-1.94, -.03, 4.26]); ax = unit(Lwr - Lel); fore = lambda p: .42 - (np.array([-abs(p[0]), p[1], p[2]]) - Lel) @ ax
arms = cut(cut([t for t in trk], lambda p: -armhole(p) + .30), fore); ca = m.chart()
for sgn in (1, -1):
    part = [t for t in arms if np.sign(t['p'][:, 0].mean()) == sgn]; a = len(m.faces); lay(part, 'skin', lambda t, i: t['uv'][i] / 190, ca, lambda t, i: [*t['uv'][i], 1])
    if sgn < 0: [f.__setitem__('copy', True) for f in m.faces[a:]]
for f in m.faces:  # the skin under the upper-arm strap moves with the upper arm only, as the strap does
    if f['mat'] != 'skin': continue
    for i, q in enumerate(f['p']):
        d_, a_ = np.array([-abs(q[0]), q[1], q[2]]) - Lsh, Lel - Lsh; t_ = d_ @ a_ / (a_ @ a_); k = (1 - ss(.10, .26, abs(t_ - .435))) * (1 - ss(.36, .44, np.linalg.norm(d_ - a_ * t_))) * ss(.68, .80, abs(q[0])); f['w'][i] = f['w'][i] * (1 - k) + only(**{'arm_1_%s_1' % ('R' if q[0] > 0 else 'L'): 1})(q) * k
chest = cut(cut(cut(trk, lambda p: p[2] - neckline(p[0]) + .02), lambda p: .62 - abs(p[0])), lambda p: 5.90 - p[2]); chest = [dict(t, n=np.array([unit(unit(n) * (1 - k) + unit(np.array([q[0] * 1.3, .62, .30])) * k) for q, n in zip(t['p'], t['n']) for k in [ss(.02, .16, q[1]) * ss(5.66, 5.84, q[2])]])) for t in chest]; cn = m.chart(); lay(chest, 'skin', lambda t, i: t['uv'][i] / 190, cn, lambda t, i: [465 - abs(t['uv'][i][0] - 465) if t['p'][:, 1].mean() > 0 else t['uv'][i][0], t['uv'][i][1], 1])
off = lambda tr, d: [dict(t, p=t['p'] + unit(t['n']) * d) for t in tr]
shirt = cut(cut(cut(off(trk, .015), lambda p: neckline(p[0]) - p[2]), lambda p: opening(p[2]) + .07 - abs(p[0])), lambda p: p[1] - .05)
lay(shirt, 'shirt', lambda t, i: [-t['p'][i][0], t['p'][i][2]], m.chart(), lambda t, i: (lambda x, z: [cx(z) - x * (150 if x > 0 else 132), py(z), 1])(t['p'][i][0], t['p'][i][2]))
# the vest: the trunk, a little bigger, open in front
vest = cut(cut(cut(off([dict(t, p=t['p'] * [1.05, 1, 1]) for t in trk], .075), armhole), lambda p: abs(p[0]) - opening(p[2]) + (9 if p[1] < 0 else 0)), lambda p: np.hypot(p[0], p[1] + .2) - .56 if p[2] > 6.12 else 1)
fr, bk = [t for t in vest if t['n'].mean(0)[1] > -.05], [t for t in vest if t['n'].mean(0)[1] <= -.05]
ch = m.chart(); s0 = [t for t in fr if t['p'][:, 0].mean() > 0]; lay(s0, 'coat', lambda t, i: [-t['p'][i][0] + .25 * t['p'][i][1], t['p'][i][2]], ch)
a = len(m.faces); lay([t for t in fr if t['p'][:, 0].mean() <= 0], 'coat', lambda t, i: [t['p'][i][0] + .25 * t['p'][i][1], t['p'][i][2]], ch); [f.__setitem__('copy', True) for f in m.faces[a:]]
lay(bk, 'coat', lambda t, i: [t['p'][i][0], t['p'][i][2]], m.chart())
# torn fleece around the armholes
E_ = {}
for t in vest:
    for i in range(3):
        a, b = t['p'][i], t['p'][(i + 1) % 3]
        if abs(armhole(a / 1)) < .012 and abs(armhole(b)) < .012: E_[tuple(np.round(np.r_[a, b], 3))] = (a, b)
tuft = Mesh(); tc = tuft.chart()
for a, b in E_.values():
    n = max(1, int(round(np.linalg.norm(b - a) / .11))); s_ = np.sign(a[0]); hub = np.array([s_ * .8, -.15, 5.8])
    for k in range(n):
        for lay_ in (0, 1):
            p, q = a + (b - a) * (k - .35 + .4 * lay_) / n, a + (b - a) * (k + 1.35 + .4 * lay_) / n; hh = unit((p + q) / 2 - hub); L = g_.uniform(.07, .12) - .02 * lay_; tip = (p + q) / 2 + np.array([s_ * L, 0, g_.uniform(-.04, .02)]) - hh * (.015 + .03 * lay_)
            base = np.array([-s_ * .09, 0, 0]) + hh * (.03 + .02 * lay_); o_ = [p + base, q + base, tip + (q - p) * .22, tip - (q - p) * .22]; nn = np.cross(o_[1] - o_[0], o_[2] - o_[0]); r_ = g_.integers(0, 4) * .14
            if nn @ hh < 0: o_ = [o_[1], o_[0], o_[3], o_[2]]
            tuft.face(o_, 'fleece', [hh] * 4, [[r_, 0], [r_ + .2, 0], [r_ + .15, .2], [r_ + .05, .2]], [False] * 4, tc, seed=1)
a = len(m.faces); put(tuft, trunk)
for f in m.faces[a:]: f['w'] = [trunk((np.asarray(f['p'][0]) + np.asarray(f['p'][1])) / 2)] * len(f['p'])  # each tuft moves as one piece, so a raised arm cannot stretch it
# the collar: fleece, from behind the neck over the shoulders and down the opening. inner, outer edge; places on the picture
f_ = lambda x, z, d: [x, skin(min(x, .78), z) + d, z]
col = [([0, -.40, 6.50], [0, -.80, 6.16], (386, 232), (352, 236)), ([.22, -.35, 6.50], [.48, -.76, 6.24], (387, 224), (360, 230)), ([.345, -.17, 6.44], [.76, -.34, 6.42], (388, 212), (366, 218)), ([.385, .04, 6.27], [.84, .02, 6.34], (386, 239), (348, 239)),
    (f_(.44, 6.05, .10), f_(.86, 6.02, .17), (398, 276), (334, 281)), (f_(.41, 5.87, .10), f_(.88, 5.74, .20), (410, 306), (345, 322)), (f_(.34, 5.61, .10), f_(.68, 5.56, .15), (421, 341), (373, 351)), (f_(.31, 5.36, .10), f_(.46, 5.33, .13), (425, 376), (402, 378)), (f_(.31, 4.95, .09), f_(.36, 4.95, .10), (424, 431), (418, 431))]
cp, cs = [], []
for i, o_, si, so in col:
    i, o_ = np.array(i, float), np.array(o_, float); wall = i + (np.array([.02, -.05 if i[1] < -.1 else 0, 0]) if i[2] > 6.2 else np.array([.035, 0, 0])); wall[2] = min(i[2] - .03, ip(i[1], [-.40, -.17, .04], [6.05, 6.07, 6.03])) if i[2] > 6.2 else i[2] - .01; wall[1] = wall[1] if i[2] > 6.2 else i[1] - .13; row, rs = [wall if i[0] else wall * [0, 1, 1]], [si]
    for k in np.linspace(0, 1, 5): up = np.array([0, .45, .6]) if i[2] < 6.3 else np.array([0, 0, 1.0]); row.append(i + (o_ - i) * k + up * .09 * np.sin(np.pi * k) ** .7); rs.append([si[0] + (so[0] - si[0]) * k, si[1] + (so[1] - si[1]) * k])
    row.append(o_ + unit(np.array([0, -.10, -.03]) if i[2] < 6.3 else np.array([0, 0, -1])) * .10); rs.append(rs[-1]); cp.append(row); cs.append([[*q[:2], float(i[1] > .05 and n_ > 0)] for n_, q in enumerate(rs)])
both(grid(cp, 'fleece', cs, out=[.3, -.6, 5.6]), trunk)
edge = [[[opening(z) + dx, (skin(min(opening(z) + dx, .5), z) or .5) + dy, z] for dx, dy in ((-.035, .03), (-.03, .105), (.045, .12), (.05, .06))] for z in (5.05, 4.85, 4.65, 4.44)]
both(grid(edge, 'leather', [[[x, y] for x in (426, 425, 419, 418)] for y in (425, 450, 474, 497)], out=[.35, -.5, 4.8]), trunk)
# ---- the coat's tails, open in front, split behind ----
rows, srcs = [], []; NC = 11
for z in (4.62, 4.40, 4.10, 3.70, 3.25, 2.85, 2.30):
    rx, ry = ip(z, [2.3, 3.2, 4.0, 4.4, 4.62], [1.24, 1.05, .85, .72, .65]), ip(z, [2.3, 3.2, 4.0, 4.4, 4.62], [.96, .82, .70, .60, .55]); a0 = ip(z, [2.3, 3.2, 4.4, 4.62], [36, 33, 27, 30]); a1 = 180 - ip(z, [2.3, 3.4, 3.6], [9, 2, 0]); row, rs = [], []
    for j in range(NC):
        k = j / (NC - 1); a = np.radians(a0 + (a1 - a0) * k); fold = 1 + .035 * np.cos(j * 2.4) * ip(z, [2.3, 4.0], [1, 0]); q = np.array([rx * np.sin(a) * fold, .10 + ry * np.cos(a) * fold, z])
        if z == 2.30: q[2] += (.13 if j % 2 else -.10) * (1 if j else -.6) + .22 * k
        row.append(q); v = ip(z, [2.3, 3.0], [1, 0]); u_ = min(k / .42, 1); rs.append([(338 + 19 * (1 - v)) + ((230 + 11 * (1 - v)) - (338 + 19 * (1 - v))) * u_, (722 + (793 - 722) * v) - 33 * v * u_, float(z < 3.1) * (1 - ss(.7, 1.0, np.float64(k / .42)))])
    rows.append(row); srcs.append(rs)
tail = grid(rows, 'coat', srcs, out=[0, .1, 3.4]); lin = grid(np.array(rows) * [.975, .975, 1], 'lining', out=[0, .1, 3.4]); hem = lambda q: (lambda k: HIPS(q) * k + robe(q) * (1 - k))(float(ss(3.05, 3.95, q[2]))); both(tail, hem); both(back(lin), hem)
# ---- trousers: one leg, painted from her left thigh, the back the same turned round ----
LEG = [(4.05, .40, .10, .44, .52), (3.70, .47, .09, .46, .50), (3.30, .55, .08, .45, .47), (2.95, .62, .07, .43, .45), (2.68, .68, .06, .42, .45), (2.45, .71, .04, .41, .44), (2.22, .74, .00, .43, .44), (2.00, .76, -.06, .38, .40), (1.85, .77, -.08, .34, .36)]
LS = [((880, 215), (1085, 215)), ((872, 320), (1088, 320)), ((835, 440), (1090, 440)), ((835, 540), (1200, 520)), ((850, 640), (1205, 640)), ((872, 720), (1200, 660)), ((880, 790), (1030, 790)), ((880, 800), (1030, 800)), ((880, 820), (1030, 820))]
def leg_at(z): return [ip(z, [r[0] for r in LEG[::-1]], [r[k] for r in LEG[::-1]]) for k in (1, 2, 3, 4)]
rows, srcs = [], []; NL = 14
for (z, x0, y0, rx, ry), ((lx, ly), (hx, hy)) in zip(LEG, LS):
    row, rs = [], []
    for j in range(NL):
        a = 2 * np.pi * j / NL; w = 1 + (.03 * np.cos(3 * a + z * 5) if z < 3.6 else 0); row.append([x0 + rx * np.sin(a) * w, y0 + ry * np.cos(a) * w, z]); k = abs(((np.degrees(a) + 90) % 360) - 180) / 180; k = .06 + .88 * k; rs.append([180 + (hx + (lx - hx) * k) / 3 if False else 180 + (lx + (hx - lx) * (1 - k)) / 3, 520 + (ly + (hy - ly) * (1 - k)) / 3])
    rows.append(row); srcs.append(rs)
both(grid(rows, 'cloth', srcs, closed=True, out=[.62, .05, 3.0]), leg)
pel = [[[rx * np.sin(a), .12 + ry * np.cos(a), z] for a in np.radians(np.arange(0, 360, 30))] for z, rx, ry in ((4.55, .56, .46), (4.2, .66, .54), (3.9, .72, .56), (3.62, .50, .46), (3.42, .16, .30))]
put(grid(pel, 'cloth', closed=True, out=[0, .1, 4]), HIPS)
# ---- boots ----
SH_ = [(2.02, .76, -.07, .42, .43), (1.62, .80, -.13, .40, .42), (1.22, .85, -.20, .37, .40), (.88, .92, -.26, .34, .37), (.55, .99, -.24, .35, .40), (.38, 1.0, -.22, .35, .42)]
def boot_at(z): return [ip(z, [r[0] for r in SH_[::-1]], [r[k] for r in SH_[::-1]]) for k in (1, 2, 3, 4)]
ring = lambda z, d, a: (lambda c_: [c_[0] + (c_[2] + d) * np.sin(np.radians(a)), c_[1] + (c_[3] + d) * np.cos(np.radians(a)), z])(boot_at(z))
both(grid([[ring(z, 0, a) for a in range(0, 360, 36)] for z, *_ in SH_], 'leather', closed=True, out=[.85, -.2, 1.2]), feet)
pp = lambda a: abs(((a + 90) % 360) - 180) / 180
cuff = [[ring(z, d, a) if z < 2.0 else [*(np.array(ring(2.0, d, a))[:2]), z] for a in np.linspace(62, 298, 11)] for z, d in ((2.10, .04), (2.06, .11), (1.86, .13), (1.62, .15))]
for j in range(11): cuff[3][j][2] += (.07 if j % 2 else -.03)
cus = [[[180 + (x0 + (x1 - x0) * k) / 3, 740 + (y0 + (y1 - y0) * k) / 3] for k in [abs(1 - 2 * ((j / 10 * 2) % 1)) * .9 + .05 for j in range(11)]] for x0, y0, x1, y1 in ((900, 262, 1030, 292), (895, 275, 1025, 305), (885, 330, 1012, 370), (868, 380, 1000, 435))]
both(grid(cuff, 'leather', cus, out=[.76, -.07, 1.9]), leg)
SP = [((238, 306), (468, 366)), ((222, 400), (452, 425)), ((206, 490), (432, 520)), ((203, 575), (404, 610)), ((188, 640), (388, 680)), ((168, 706), (362, 744))]
rows, srcs = [], []
for i, z in enumerate((2.06, 1.78, 1.45, 1.12, .84, .60)):
    row, rs = [], []; wd = (66, 62, 60, 60, 62, 72)[i]
    for j in range(7):
        k = j / 6; row.append(ring(z + ((-.05, .07, 0, .05, .0, .06, -.04)[j] if i == 0 else (-.06, .05, -.02, .04, -.02, .05, -.07)[j] if i == 5 else 0), .085 + (.03 if i in (0, 5) else 0), wd - 2 * wd * k)); (l0, l1), (h0, h1) = SP[i]; k = .04 + .92 * k; rs.append([180 + (l0 + (h0 - l0) * k) / 3, 740 + (l1 + (h1 - l1) * k) / 3])
    e = [ring(z, -.03, wd + 6)], [ring(z, -.03, -wd - 6)]; rows.append(e[0] + row + e[1]); srcs.append([rs[0]] + rs + [rs[-1]])
both(grid(rows, 'bark', srcs, out=[.85, -.3, 1.3]), leg)
FT = [(-.70, .99, .05, .16), (-.66, .99, .20, .36), (-.52, .99, .30, .50), (-.25, 1.02, .35, .62), (.08, 1.06, .36, .60), (.32, 1.10, .37, .50), (.52, 1.14, .40, .45), (.74, 1.17, .38, .39), (.90, 1.19, .29, .28), (.97, 1.20, .16, .16)]
def arc(y, x0, hw_, h, n=9, up=.10): return [[x0 + hw_ * np.sign(np.cos(a)) * abs(np.cos(a)) ** .75, y, up + (h - up) * np.sin(a) ** .85] for a in np.linspace(0, np.pi, n)]
both(grid([arc(*r) for r in FT[:7]], 'leather', out=[1.06, .1, .1]), feet)
cap = [arc(y, x0, w + .025, h + .025) for y, x0, w, h in FT[6:] + [(1.0, 1.2, .03, .12)]]; both(grid(cap, 'gold', [[[253 - (q[0] - 1.16) * 100, ip(y, [.5, .97], [1020, 1058]) + (1 - np.sin(np.pi * j / 8)) * 14] for j, q in enumerate(r)] for r, (y, *_) in zip(cap, FT[6:] + [(1.0, 1.2, .03, .12)])], out=[1.17, .6, .05]), feet)
st = [arc(y, x0, w + d, h + d) for y, x0, w, h, d in ((.02, 1.055, .36, .61, -.02), (.03, 1.055, .36, .61, .05), (.27, 1.09, .37, .52, .05), (.28, 1.09, .37, .52, -.02))]
both(grid(st, 'gold', [[[230 + 68 * j / 8, v + (abs(j - 4) / 4) ** 2 * 12] for j in range(9)] for v in (980, 981, 995, 996)], out=[1.07, .15, .1]), feet)
so = [(y, x0 + s_ * (w + .05)) for s_ in (1,) for y, x0, w, h in FT[1:]] + [(1.03, 1.20)] + [(y, x0 - (w + .05)) for y, x0, w, h in FT[:0:-1]] + [(-.72, .99)]
mid_ = lambda q, k, z: [1.1 + (q[1] - 1.1) * k, .12 + (q[0] - .12) * k, z]; sole = [[mid_(q, k, z) for q in so] for z, k in ((.0, .95), (.03, 1.0), (.10, 1.0), (.13, .93))]; both(grid(sole, 'sole', closed=True, out=[1.1, .1, .05]), feet)
# knee plates: her left one in the picture
rows, srcs = [], []
for z, hw_, l, h in ((2.78, .20, (1078, 66), (1194, 50)), (2.70, .27, (1048, 105), (1206, 88)), (2.45, .29, (1048, 170), (1212, 160)), (2.28, .27, (1056, 220), (1208, 215)), (2.16, .17, (1108, 268), (1190, 262))):
    x0, y0, rx, ry = leg_at(z); row, rs = [], []
    for k in np.linspace(0, 1, 6): x = hw_ * (1 - 2 * k); row.append([x0 + x, y0 + ry * np.sqrt(max(0, 1 - (x / rx) ** 2)) + (.10 if 0 < k < 1 and 2.2 < z < 2.75 else .045), z]); rs.append([180 + (l[0] + (h[0] - l[0]) * k) / 3, 740 + (l[1] + (h[1] - l[1]) * k) / 3])
    row = [[row[0][0] + .01, row[0][1] - .09, z]] + row + [[row[-1][0] - .01, row[-1][1] - .09, z]]; rs = [rs[0]] + rs + [rs[-1]]; rows.append(row); srcs.append(rs)
both(grid(rows, 'gold', srcs, out=[.71, -.2, 2.45]), leg)
# ---- belts ----
def belt(z0, h, tilt, rx, ry, src=None, thick=.05, n=20, turn=0):
    row = []
    for dz, d in ((-h / 2, -.10), (-h / 2, thick), (h / 2, thick), (h / 2, -.14)): row.append([[(rx + d) * np.sin(a), .11 + (ry + d) * np.cos(a), z0 + dz + tilt * np.sin(a + turn)] for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
    return grid(row, 'leather', None if src is None else [[src(a, i) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)] for i in range(4)], closed=True, out=[0, .11, z0])
def bsrc(a, i):
    d = (np.degrees(a) + 180) % 360 - 180; x = np.sin(np.radians(d)) * .8; px = 482 - x * 140; return [px, (546, 546, 508, 508)[i] - (px - 482) * (-.02), float(-32 <= d <= 58)]
put(belt(4.34, .27, 0, .73, .60, bsrc), HIPS)
def cross(s_):
    def f(a, i):
        d = (np.degrees(a) + 180) % 360 - 180; k = d / 80 * s_; q = (885 + (385 - 885) * k, 122 + (262 - 122) * k, 34) if s_ > 0 else (905 + (1110 - 905) * k, 145 + (208 - 145) * k, 30); return [180 + q[0] / 3, 520 + (q[1] + (q[2] if i < 2 else -q[2])) / 3, float(-2 <= d * s_ <= 80)]
    return f
put(belt(4.05, .17, -.24, .865, .715, cross(1), .03), HIPS); put(belt(4.04, .17, .24, .85, .70, cross(-1), .03), HIPS)
def plaque(c0, w, h, d, px, mat, bulge=0, n=2, quad=None):  # a raised plate facing forward, painted from a rectangle of the picture (x0, y0, x1, y1)
    X, Z = np.linspace(-1, 1, n + 1), np.linspace(1, -1, n + 1); P = [[[c0[0] - x * w / 2, c0[1] + d + bulge * (1 - x * x) * (1 - z * z), c0[2] + z * h / 2] for x in X] for z in Z]; S_ = [[[px[0] + (x + 1) / 2 * (px[2] - px[0]), px[1] + (1 - z) / 2 * (px[3] - px[1])] for x in X] for z in Z]
    if quad: q = np.array(quad, float); S_ = [[list((q[0] * (1 - (x + 1) / 2) + q[1] * (x + 1) / 2) * (z + 1) / 2 + (q[3] * (1 - (x + 1) / 2) + q[2] * (x + 1) / 2) * (1 - z) / 2) for x in X] for z in Z]
    P = [[[p[0], p[1] - d, p[2]] for p in P[0]]] + P + [[[p[0], p[1] - d, p[2]] for p in P[-1]]]; S_ = [S_[0]] + S_ + [S_[-1]]; P = [[[r[0][0], r[0][1] - d, r[0][2]]] + r + [[r[-1][0], r[-1][1] - d, r[-1][2]]] for r in P]; S_ = [[r[0]] + r + [r[-1]] for r in S_]
    return grid(P, mat, S_, out=[c0[0], c0[1] - 1, c0[2]])
put(plaque([0, .76, 4.34], .42, .36, .05, (453.5, 507, 511.5, 557), 'gold'), HIPS)
turn = lambda a: rot([0, 0, 1], a)
po = plaque([0, 0, 0], .46, .62, .20, None or (0, 0, 1, 1), 'leather', .06, 2, [(306, 491), (354, 502), (345, 577), (287, 563)]); pr = np.array([.77, .22, 4.02]); put(po, HIPS, turn(-62), pr, share=(ps := {})); put(mirror(po), HIPS, turn(62), pr * [-1, 1, 1], share=ps)
# ---- hanging crystals, painted from the picture ----
def hang(r, h, px, cap=.10, flat=.62, seed=0):
    # px: x middle, y top, half width, height on the picture. The point hangs down; z = 0 is its top
    pl = [(np.array([np.cos(a), np.sin(a) / flat, 0]), r) for a in np.radians((0, 180))] + [(np.array([np.cos(a), np.sin(a), 0]), r * (.80 if abs(np.sin(a)) < .95 else flat)) for a in np.radians((50, 90, 130, 230, 270, 310))]
    for a in np.radians((0, 60, 120, 180, 240, 300)): pl += [(np.array([np.cos(a) * h * .30, np.sin(a) * h * .30, -r]), r * h * 1.0), (np.array([np.cos(a) * h * .22, np.sin(a) * h * .22, r * .7]), r * .75 * h * .22 / 1.0)]
    pl = [(n, d / np.linalg.norm(n)) for n, d in pl]; o = polytope(pl, 'hung')
    for f in o.faces:
        f['src'] = np.array([[px[0] - p[0] / r * px[2], px[1] - p[2] / h * px[3], 1] for p in f['p']]); f['uv'] = np.array([[p[0] * np.sign(f['n'][0][1] or 1), p[2]] for p in f['p']]) if abs(f['n'][0][1]) > .35 else f['uv']
    o.add(lathe([(cap * .85, -.05), (cap * .95, .02), (cap * .7, .04), (cap * .72, .09), (0, .11)], 6, 'gold')); o.add(tube([[np.cos(a) * .05, 0, .155 + np.sin(a) * .05] for a in np.linspace(0, 2 * np.pi, 6)], .017, 3, 'gold')); return o
H = lambda x, y: (180 + x / 3, 520 + y / 3)
def hung(o, x, z, rig, d=.12, share=None, y=None):
    a = np.arctan2(x, 1); rx, ry = ip(z, [3.2, 4.0, 4.4], [1.10, .92, .76]), ip(z, [3.2, 4.0, 4.4], [.86, .76, .64]); yy = y if y is not None else .10 + ry * np.sqrt(max(0, 1 - (x / rx) ** 2)); p = np.array([x, yy + d, z]); put(o, rig, turn(-np.degrees(np.arcsin(np.clip(x / rx, -1, 1))) * .7), p, share, rigid=p)
big = hang(.215, .80, (*H(557, 290), 25.5, 97)); sm = hang(.17, .57, (*H(400, 385), 22, 72)); s2 = hang(.13, .47, (*H(681, 290), 17, 59)); q1, q2, q3 = {}, {}, {}
hung(big, .70, 3.66, robe, .14, q1); hung(sm, 1.00, 3.42, robe, .12, q2); hung(s2, .43, 3.68, robe, .14, q3); hung(sm, -.46, 3.56, robe, .14, q2); hung(big, -.78, 3.74, robe, .12, q1); hung(s2, -1.02, 3.80, robe, .10, q3)
Z2 = lambda x, y: (210 + .32 * x, 290 + .32 * y); c1 = hang(.125, .43, (*Z2(527, 385), 15.5, 53), .10); c2 = hang(.125, .45, (*Z2(430, 465), 14.5, 51), .10); q4, q5 = {}, {}
for o, x, z, sh in ((c1, .57, 5.10, q4), (c2, .73, 4.92, q5), (c1, -.66, 5.05, q4)): hung(o, x, z, trunk, .12, sh, y=(skin(min(abs(x), .55), z + .1) or .4) + .05)
for x, z0, z1 in ((.57, 5.30, 5.72), (.73, 5.12, 5.62), (-.66, 5.25, 5.66)): put(tube([[x, (skin(min(abs(x), .55), z) or .4) + .15, z] for z in (z0, (z0 + z1) / 2, z1)], .022, 4, 'leather'), trunk)
# the strap with its buckle, down her right side
rows, srcs = [], []
for z, x, (a, b), v in ((6.18, .72, (395, 480), 5), (5.95, .74, (400, 480), 60), (5.72, .75, (398, 478), 165), (5.50, .74, (395, 475), 250), (5.32, .73, (386, 440), 330)):
    y = (skin(.70 if z < 6 else .62, z) or .2) + .13; rows.append([[x + .09, y - .10, z], [x + .085, y - .02, z], [x - .085, y + .03, z], [x - .09, y - .06, z]]); srcs.append([Z2(a, v), Z2(a + 3, v), Z2(b - 3, v), Z2(b, v)])
put(grid(rows, 'leather', srcs, out=[.72, -.4, 5.7]), trunk)
# ---- her head: Mikella's loops on the turnaround's volumes. Neck foot and trapezius: head.py. 'final': where it ends up; it is painted at the size the hair is made in ----
import head as hd_
option = lambda k, v: next((float(a.split('=')[1]) for a in sys.argv if a.startswith(k + '=')), v)
HEAD_SIZE, HEAD_UP = option('head', 1.18), option('up', .0); FACE, CHIN, FORE = option('face', 1.15), option('chin', 6.30), option('fore', .265)  # face: how much bigger than Mikella's; chin: its height; fore: how far forward
O_ = np.array([0, -.08, 6.30])
def small(q): k = ss(6.0, 6.28, q[2]); return q + (O_ + (q - [0, 0, HEAD_UP] - O_) / HEAD_SIZE - q) * k
def on_her(p): return np.array([p[0] * FACE, p[1] * FACE + FORE, CHIN + (p[2] - 5.832) * FACE])
neckrig = lambda q: (lambda k: HEAD(q) * k + trunk(q) * (1 - k))(float(np.clip((q[2] - 6.0) / .3, 0, 1)))
def lay_final(q, n, mat, uv, chart, src, rig): m.face([small(a) for a in q], mat, [unit(a) for a in n], uv, [False] * 3, chart, seed=0); f = m.faces[-1]; f['final'] = (q, unit(n)); f['src'] = src; f['w'] = [rig(a) for a in q]
c_ = m.chart()
hs_ = [t for t in soup(G, G['G'] == 0) if t['uv'][:, 0].max() <= 256 and t['uv'][:, 1].max() <= 366 and t['p'][:, 2].min() >= 5.45]; HP = np.array([[on_her(q) for q in t['p']] for t in hs_]); onto = hd_.onto_turn(np.unique(np.round(HP.reshape(-1, 3), 4), axis=0)); HQ = onto(HP.reshape(-1, 3)); HB = np.array([hd_.ball(onto(np.array([on_her(q) for q in t['p']]))) for t in soup(G, np.isin(G['G'], (9, 10)))]); HQ = hd_.lids(HQ, HB)(HQ).reshape(-1, 3, 3); FT = hd_.foot(HQ, skin)
HN = {}; key_ = lambda q: tuple(np.round(q, 3))
for q0, q, t in zip(HP, HQ, hs_):
    n = np.cross(q[1] - q[0], q[2] - q[0]); n = n if n @ t['n'].mean(0) > 0 else -n
    for a in q0: HN[key_(a)] = HN.get(key_(a), 0) + n
for q0, q, t in zip(HP, HQ, hs_):
    if (q[:, 1].max() < .02 and q[:, 2].min() > 6.93) or (q[:, 1].max() < -.16 and q[:, 2].min() > 6.62 and np.abs(q[:, 0]).max() < .30) or (q[:, 1].max() < .20 and q[:, 2].min() > 7.08): continue  # under her hair for good
    s_ = 1 if q0[:, 0].mean() > 0 else -1
    for u in cut([dict(p=q, n=np.array([unit(HN[key_(a)]) for a in q0]), uv=t['uv'], w=None)], lambda a: a[2] - hd_.seam(np.degrees(np.arctan2(a[0], a[1] + .05))) + .010 if a[2] < 6.45 else 1):  # ends where the neck's foot begins
        nn = []
        for a, b in zip(u['p'], u['n']):
            an = np.arctan2(a[0], a[1] + .05); k = 1 - ss(.0, .07, a[2] - hd_.seam(np.degrees(an))) if a[2] < 6.55 else 0; b = unit(unit(b) * (1 - k) + unit(np.array([np.sin(an), np.cos(an), -.04])) * k)
            k = .85 * float(np.exp(-((abs(a[0]) - .15) / .055) ** 2 - ((a[2] - 6.475) / .035) ** 2)) * (a[1] > .15); nn.append(unit(b * (1 - k) + unit(np.array([a[0] * 1.6, 1, 0])) * k))
        lay_final(u['p'], nn, 'face', np.c_[-s_ * u['uv'][:, 0], -u['uv'][:, 1]] / 200, c_, np.c_[s_ * u['uv'][:, 0], u['uv'][:, 1], np.ones(3)], neckrig)
c_ = m.chart(); gap = [(0, 6.4747), (.04, 6.475), (.07, 6.4655), (.101, 6.457), (.128, 6.457)]; lp_ = HQ.reshape(-1, 3); lp_ = lp_[lp_[:, 1] > .3]  # Mikella's lips do not quite touch: a strip behind them, painted like the skin before it
gp = [[np.array([x, lp_[np.hypot(lp_[:, 0] - x, lp_[:, 2] - z) < .02][:, 1].min() - .008, z + d]) for d in (.008, -.008)] for x, z in gap]
for s_ in (1, -1):
    for (a, b), (c__, d_) in zip(gp, gp[1:]):
        for q in ((a, b, d_), (a, d_, c__)): q = np.array(q)[::1 if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else -1]; q = q if s_ > 0 else q[::-1] * [-1, 1, 1]; lay_final(q, np.array([[0, 1, 0]] * 3), 'face', q[:, [0, 2]] * [-1, 1], c_, np.zeros((3, 3)), neckrig)
for g in (9, 10):  # the eyes bend exactly as the lids around them did, and sit a little deeper
    c_ = m.chart()
    for t in soup(G, G['G'] == g):
        q0 = np.array([on_her(q) for q in t['p']]); q = hd_.ball(onto(q0)); n = np.array([unit(np.linalg.inv(np.stack([(onto(a + e)[0] - onto(a - e)[0]) / 2e-3 for e in np.eye(3) * 1e-3], 1)).T @ b) for a, b in zip(q0, t['n'])]); lay_final(q, n, 'eye', t['uv'] / 420, c_, np.c_[t['uv'], np.ones(3)], HEAD)
print('head', len(m.faces), 'lowest', min(f['final'][0][:, 2].min() for f in m.faces if f['mat'] == 'face').round(3))
c_ = m.chart(); FC = np.concatenate([FT, FT[:, :1]], 1); dn = np.gradient(np.concatenate([FT[:, -1:], FT, FT[:, :1]], 1), axis=1)[:, 1:-1]; FN = np.cross(dn, np.gradient(FT, axis=0)); FN = unit(FN); FN = FN if (FN * (FT - [0, -.08, 5.7])).sum() > 0 else -FN
fr_ = lambda q: ss(.02, .16, q[1]) * (1 - ss(5.93, 6.03, q[2])); FN = np.array([[unit(n * (1 - fr_(q)) + unit(np.array([q[0] * 1.3, .62, .30])) * fr_(q)) for n, q in zip(a, b)] for a, b in zip(FN, FT)]); an_ = np.arange(FT.shape[1]) * 2 * np.pi / FT.shape[1]; ra_ = np.stack([np.sin(an_), np.cos(an_), 0 * an_ - .04], 1); FN[0] = unit(ra_); FN[1] = unit(ra_ * .75 + FN[1] * .25); FN = np.concatenate([FN, FN[:, :1]], 1); rr_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(FC, axis=0), axis=2).mean(1))]
for i in range(len(FC) - 1):
    for j in range(FC.shape[1] - 1):
        k4 = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
        for t3 in ((0, 1, 2), (0, 2, 3)):
            q = np.array([FC[k4[x]] for x in t3]); n = np.array([FN[k4[x]] for x in t3]); u = np.array([[(.24 + rr_[k4[x][0]]) * np.sin(k4[x][1] * 2 * np.pi / 24), (.24 + rr_[k4[x][0]]) * np.cos(k4[x][1] * 2 * np.pi / 24)] for x in t3])
            if np.cross(q[1] - q[0], q[2] - q[0]) @ n.sum(0) < 0: q, n, u = q[::-1], n[::-1], u[::-1]
            lay_final(q, n, 'neck', u, c_, q, neckrig)
AT = {'ear': len(m.faces)}
AT['hair'] = len(m.faces)
# ---- hair: swept up and back to a high tie at the crown ----
def finals(a):  # these faces are where they belong already
    for f in m.faces[a:]: f['final'] = (np.array(f['p'], float), np.array(f['n'], float)); f['p'] = np.array([small(q) for q in f['p']])
C0, RT = np.array([0, -.02, 6.92]), np.array([0, -.315, 7.115]); d1 = unit(RT - C0); skull = hd_.Skull(HQ); NV = 24; rows = [[] for _ in range(7)]
for j in range(NV):
    v = 360 * j / NV; a = v if v <= 180 else v - 360; front = abs(a) <= 75; ra = np.array([np.sin(np.radians(a)), np.cos(np.radians(a)), 0])
    zl = float(hd_.hairline(a)) if front else float(np.interp(abs(a), *np.array(hd_.HAIR_NAPE).T)); q0 = skull.at(a, zl, .003) if front else np.array([0, -.05, zl]) + ra * hd_.hair_edge([0, -.05, zl], ra) * .95; rows[0].append(q0); d0 = unit(q0 - C0); th = np.arccos(np.clip(d0 @ d1, -1, 1))
    for i, u in enumerate((.10, .28, .5, .72, .9), 1):
        if i == 1 and front: rows[1].append(skull.at(a, zl + .05, .020)); continue
        d = unit((np.sin((1 - u) * th) * d0 + np.sin(u * th) * d1) / max(np.sin(th), 1e-6)); q = C0 + d * hd_.hair_edge(C0, d) * (1 + (.022 if j % 2 else -.002) * np.sin(np.pi * min(u * 1.6, 1)))
        r = np.hypot(q[0], q[1] + .05); b = np.degrees(np.arctan2(q[0], q[1] + .05)); need = skull.out(b, q[2], 0) + .016 if q[2] > 6.88 and r > .02 else 0; q[:2] = np.array([0, -.05]) + (q[:2] - [0, -.05]) * max(1, need / max(r, 1e-3)); rows[i].append(q)
    e = d0 - d1 * (d0 @ d1); rows[6].append(RT + unit(e) * .07)
put(grid(rows, 'hair', closed=True, out=C0), HEAD); hair_only = hd_.Skull(np.array([f['p'] for f in m.faces[AT['hair']:]])); hairy = hd_.Skull(np.concatenate([HQ, np.array([f['p'] for f in m.faces[AT['hair']:]])])); finals(AT['hair'])
AT['lock'] = len(m.faces)
def lock(path, r0, sides=4, flat=.45, n=7, share=None, rig=HEAD, mat='lock'):  # a strand that ends in a point
    q = np.array(path, float); t = np.linspace(0, len(q) - 1, n); i = np.clip(t.astype(int), 0, len(q) - 2); fr = (t - i)[:, None]; a_, b_ = q[np.maximum(i - 1, 0)], q[np.minimum(i + 2, len(q) - 1)]
    sm = .5 * (2 * q[i] + (q[i + 1] - a_) * fr + (2 * a_ - 5 * q[i] + 4 * q[i + 1] - b_) * fr ** 2 + (3 * q[i] - a_ - 3 * q[i + 1] + b_) * fr ** 3); k = np.linspace(0, 1, n); o = tube(sm, r0 * np.maximum(.04, (1 - k) ** .7 * (.6 + .9 * np.minimum(k * 3, 1))), sides, mat); hi = np.max([f['uv'].max(0) for f in o.faces], 0); [f.__setitem__('uv', f['uv'] / hi * [.24, .8]) for f in o.faces]; [f.__setitem__('src', np.c_[f['uv'] / [.24, .8], np.zeros(len(f['uv']))]) for f in o.faces]; put(o, rig, share=share)
def loose(path, r, both=True, sides=3, n=6):
    for s_ in ((1, -1) if both else (1,)): a = len(m.faces); lock([(x * s_, y, z) for x, y, z in path], r, sides=sides, n=n); finals(a)
def brow(x, z, off): a = min(np.linspace(-60, 60, 121), key=lambda a: abs(skull.at(a, z)[0] - x)); return tuple(skull.at(a, z, off))
loose([brow(.158, 7.03, .03), brow(.150, 6.96, .022), brow(.128, 6.905, .018), brow(.100, 6.862, .016)], .016, both=False, sides=4)  # the curl on her forehead
loose([(.31, .12, 6.86), (.350, .125, 6.75), (.40, .13, 6.665), (.465, .13, 6.615)], .017); loose([(.315, .12, 6.93), (.370, .125, 6.955), (.43, .125, 6.945), (.475, .12, 6.915)], .016)  # flicks at the cheeks and at the strap
loose([(.055, .06, 7.25), (.085, .09, 7.325), (.14, .11, 7.355), (.21, .13, 7.335), (.31, .15, 7.255)], .027, both=False, sides=4); loose([(-.085, .06, 7.25), (-.115, .08, 7.315), (-.155, .10, 7.345), (-.180, .12, 7.32), (-.195, .13, 7.27)], .024, both=False, sides=4)  # and the two that stand up behind the goggles
# the hair before her ears, from his side view: (forward, height) from under the strap to the tip, half width, how far off the skin, how far it flies out below the cheek
SIDE = [([(.170, 7.02), (.130, 6.86), (.085, 6.70), (.062, 6.55), (.075, 6.42), (.110, 6.30), (.150, 6.215)], .052, .026, .012), ([(.245, 7.04), (.220, 6.90), (.192, 6.75), (.190, 6.64), (.205, 6.545)], .042, .022, .004),
        ([(.305, 7.05), (.290, 6.93), (.264, 6.81), (.247, 6.70), (.240, 6.61)], .024, .018, 0), ([(.085, 6.99), (.045, 6.87), (.025, 6.77), (.035, 6.67)], .038, .016, 0), ([(.110, 6.93), (.045, 6.72), (.022, 6.56), (.040, 6.42), (.085, 6.31)], .018, .032, .040)]
def flat_strand(path, half, off, fly, s_, n=9):
    q = np.array(path, float); t = np.linspace(0, len(q) - 1, n); c_ = np.stack([np.interp(t, range(len(q)), q[:, x]) for x in (0, 1)], 1); d = np.gradient(c_, axis=0); d = unit(np.stack([-d[:, 1], d[:, 0]], 1)); w = half * np.interp(np.linspace(0, 1, n), [0, .25, .65, 1], [.90, 1, .80, .02]); rows = []
    X = lambda y, z: hairy.side(max(y, .09), max(z, 6.63)) + .10 * max(0, .09 - y) + (.022 + fly) * float(ss(6.66, 6.34, z))  # on the head down to the cheek, then it hangs
    for (y, z), (dy, dz), w_ in zip(c_, d, w):
        m_ = X(y, z); e = [(y + dy * w_ * g, z + dz * w_ * g) for g in (1, -1)]; x = [max(X(*p), m_ - .03) if z > 6.60 else m_ + (X(*p) - m_) * .6 for p in e]; g = min(1, w_ / half * 1.4); o_ = off * g * (1 - .5 * float(ss(6.95, 7.03, z))); tw = .55 * w_ * float(ss(6.66, 6.45, z)); f_ = 1 if e[0][0] > e[1][0] else -1
        rows.append([[x[0] + o_ * .45 - tw * f_, *e[0]], [m_ + o_ + .010 * g, y, z], [x[1] + o_ * .45 + tw * f_, *e[1]], [m_ + o_ * .3 - .010 * g, y, z]])
    rows = np.array(rows)
    for _ in range(2): rows[1:-1, :, 0] = (rows[:-2, :, 0] + 2 * rows[1:-1, :, 0] + rows[2:, :, 0]) / 4
    a = len(m.faces); o = grid(rows * [s_, 1, 1], 'lock', closed=True); hi = np.max([f['uv'].max(0) for f in o.faces], 0)
    for f in o.faces: f['uv'] = f['uv'] / hi * [.24, .8]; f['src'] = np.c_[f['uv'] / [.24, .8], np.zeros(len(f['uv']))]
    put(o, HEAD); finals(a)
for k_, (p, w_, o_, fly) in enumerate(SIDE):
    for s_ in (1, -1): flat_strand([(y, z + (.05 * (.3 if k_ % 2 else -.6) * i / (len(p) - 1) if s_ < 0 else 0)) for i, (y, z) in enumerate(p)], w_, o_, fly, s_)
AT['tail'] = len(m.faces)
# the braid, one piece: a full tail from the tie, up and over, plaited down the middle of her back, bound near the end. The plait itself is painted
braidrig = lambda q: (lambda k: HEAD(q) * k + only(spine_3_C_1=1)(q) * (1 - k))(float(np.clip((q[2] - 5.7) / .85, 0, 1)))
z_ = unit(np.array([0, -.92, .38])); x_ = np.array([1.0, 0, 0]); F_ = np.stack([x_, np.cross(z_, x_), z_], 1); a_ = len(m.faces); put(lathe([(.075, -.035), (.100, -.028), (.100, .032), (.075, .04)], 9, 'leather'), HEAD, F_, RT + z_ * .035)
by_ = lambda z: float(np.interp(z, *np.array(hd_.BRAID_Y).T))
TL = [(-.33, 7.12, .07, .07, 0), (-.41, 7.17, .11, .09, 0), (-.50, 7.185, .155, .105, 0), (-.57, 7.12, .185, .115, 0), (-.60, 6.99, .19, .12, 0), (-.62, 6.86, .185, .12, 0), (-.66, 6.74, .165, .115, 0), (-.70, 6.64, .14, .10, 0)]
for i in range(14):  # the plait: each lobe swells to its own side
    z = 6.545 - i * .112; k = i / 13; s_ = 1 if i % 2 else -1; TL.append((by_(z), z, .148 - .028 * k, .125 - .025 * k, s_)); TL.append((by_(z - .056), z - .056, .134 - .024 * k, .098 - .018 * k, 0))
TL += [(-.90, 4.93, .07, .065, 0), (-.89, 4.80, .115, .10, 0), (-.89, 4.64, .13, .11, 0), (-.89, 4.46, .09, .075, 0), (-.89, 4.28, .012, .012, 0)]
tp = np.array([(0, t[0], t[1]) for t in TL]); tt = unit(np.gradient(tp, axis=0)); rows = []
for (y, z, w_, d_, s_), t in zip(TL, tt): n_ = np.cross(t, [1.0, 0, 0]); rows.append([[w_ * np.cos(a) + s_ * .020, y, z] + n_ * d_ * np.sin(a) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
put(grid(rows, 'hair', closed=True, out=[0, -.80, 6.2]), braidrig); put(lathe([(.075, -.06), (.10, -.045), (.10, .045), (.075, .06)], 8, 'leather'), braidrig, np.eye(3), [0, -.90, 4.96]); finals(a_)
# ---- goggles, pushed up on the forehead ----
gb = [[[x * (1 + d), -.05 + y * (1 + d), z + dz] for x, y, z in [(.388 * np.sin(a), (.505 if np.cos(a) > 0 else .455) * np.cos(a) - .02, 7.14 - .15 * (1 - np.cos(a)) / 2 * 2) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)]] for dz, d in ((-.055, -.02), (-.05, .035), (.05, .035), (.055, -.02))]
AT['strap'] = len(m.faces); put(grid(gb, 'leather', closed=True, out=[0, -.05, 7.05]), HEAD); gs = {}; AT['goggles'] = len(m.faces)
for s_ in (1, -1):
    A = rot([0, 0, 1], -s_ * 17) @ rot([1, 0, 0], -90 + 20); A = A * .86; o = lathe([(.0, -.085), (.165, -.10), (.175, -.03), (.172, .06), (.160, .085), (.128, .085), (.122, .055)], 12, 'gold'); p0 = np.array([s_ * .168, .405, 7.19]); put(o, HEAD, A, p0, share=gs)
    ln = Mesh(); ring = [np.array([.125 * np.cos(a), .125 * np.sin(a), .056]) for a in np.radians(np.arange(0, 360, 30) + 30)]; hx = [np.array([.066 * np.cos(a), .066 * np.sin(a), .112]) for a in np.radians(np.arange(0, 360, 60) + 30)]
    ln.face(hx, 'crystal')
    for k in range(6): ln.face([hx[k], ring[2 * k], ring[(2 * k + 1) % 12], ring[(2 * k + 2) % 12], hx[(k + 1) % 6]], 'crystal')
    put(ln, HEAD, A, p0, share=(ls_ := gs.setdefault('lens', {})) if False else None)
AT['bridge'] = len(m.faces)
put(grid([[[x, .44 + d, 7.18 + z] for x in (.05, -.05)] for z, d in ((.05, -.03), (.045, .02), (-.045, .02), (-.05, -.03))], 'gold', out=[0, 0, 7.14]), HEAD)
AT['end'] = len(m.faces)
def drawn_in(q):  # the hair, strap and tail on a skull of the right size: eyes halfway up the head
    x, y, z = q; k = ss(6.25, 6.62, z); z2 = 6.86 + (z - 6.86) * .66 if z > 6.86 else z
    y2 = -.05 + (y + .05) * .94 if y > -.05 else (-.05 + (y + .05) * .84 if y > -.55 else y + .08); return np.array([x + (x * .885 - x) * k, y + (y2 - y) * k, z2])
def behind_ear(q): x, y, z = drawn_in(q); return np.array([x - np.sign(x) * .10 * ss(-.42, -.30, y) * (1 - ss(.04, .13, y)) * ss(6.45, 6.60, z) * (1 - ss(6.98, 7.07, z)) * ss(.2, .3, abs(x)), y, z])
def lock_in(q): x, y, z = q; return np.array([np.sign(x) * min(abs(x), .30 + max(abs(x) - .30, 0) * .55), y - .015, 6.86 + (z - 6.86) * .70 if z > 6.86 else z])
O_H = np.array([0, -.08, 6.30]); to_small = lambda q: O_H + (np.asarray(q) - O_H) / HEAD_SIZE
def goggles_in(q): s_ = np.sign(q[0]); return to_small(np.array([s_ * .159, .362, 7.113]) + rot([0, 0, 1], -s_ * 10) @ (np.asarray(q) - [s_ * .168, .405, 7.19]) * .80)  # size, place and turn from his turnaround
for a, b, fn in (('hair', 'lock', behind_ear), ('lock', 'tail', lock_in), ('tail', 'strap', drawn_in), ('strap', 'goggles', lambda q: drawn_in(q) * [1.03, 1.02, 1] + [0, 0, -.015 - .125 * (1 - ss(-.50, .30, q[1]))]), ('goggles', 'bridge', goggles_in), ('bridge', 'end', lambda q: to_small([q[0] * 1.1, .400 + (q[1] - .44) * .8, 7.105 + (q[2] - 7.18) * .75]))):
    for f in m.faces[AT[a]:AT[b]]: f['fn'] = fn
band = []
for a in np.linspace(0, 360, 28, endpoint=False):
    b = a if a <= 180 else a - 360; z = float(ip(abs(b), [0, 35, 60, 90, 120, 150, 180], [7.075, 7.045, 6.980, 6.893, 6.813, 6.770, 6.760])); r = max((hairy if abs(b) < 70 else hair_only).out(b, z + d, .2) for d in (-.035, 0, .035)); band.append((b, z, r))
R_ = np.array([r for *_, r in band]); R_ = np.maximum(R_, (np.roll(R_, 1) + 2 * R_ + np.roll(R_, -1)) / 4)
gb = [[[(r + d) * np.sin(np.radians(b)), -.05 + (r + d) * np.cos(np.radians(b)), z + dz] for (b, z, _), r in zip(band, R_)] for dz, d in ((-.042, -.02), (-.036, .014), (.036, .014), (.042, -.02))]
st_ = grid(gb, 'leather', closed=True, out=[0, -.05, 6.97]).faces; a_ = m.faces[AT['strap']:AT['goggles']]; assert len(st_) == len(a_), (len(st_), len(a_))
for f, g in zip(a_, st_): f['final'] = (np.array(g['p']), np.array(g['n'])); f['p'] = np.array([small(q) for q in g['p']])
# her skin under the hair goes in a little, so that it never shows through; the ears' tips lie closer to her head
def tucked(q):
    x, y, z = q; r = np.hypot(x, y + .05); a = np.degrees(np.arctan2(abs(x), y + .05)); zl = float(hd_.hairline(a)) if a <= 75 else float(np.interp(a, *np.array(hd_.HAIR_NAPE).T)); k = float(ss(.01, .06, z - zl))
    if k > 0 and r > .02 and r < hd_.hair_edge([0, -.05, min(z, 7.28)], np.array([x, y + .05, 0]) / r) + .02: g = 1 - (.042 + .035 * float(ss(95, 125, a))) * k / r; return np.array([x * g, -.05 + (y + .05) * g, z - .02 * k * float(ss(7.0, 7.15, z))])
    if abs(x) > .335 and a > 75: return np.array([np.sign(x) * (.335 + (abs(x) - .335) * (1 - .65 * float(ss(6.74, 6.86, z)))), y, z])
    return np.asarray(q)
for f in m.faces:
    if f['mat'] == 'face': f['final'] = (np.array([tucked(q) for q in f['final'][0]]), f['final'][1])
for f in m.faces:
    if 'final' in f: f.pop('fn', None)
for f in m.faces:
    if f['mat'] == 'skin':
        q = np.asarray(f['p'], float); k_ = np.array([ss(5.78, 5.98, z) * (1 - ss(6.03, 6.16, z)) * (1 - ss(.55, .66, abs(x))) * ss(-.15, .05, y) for x, y, z in q])[:, None]
        f['n'] = unit(np.asarray(f['n'], float) * (1 - k_) + unit(np.stack([q[:, 0] * 1.3, .62 + 0 * q[:, 0], .30 + 0 * q[:, 0]], 1)) * k_)
# ---- the texture ----
print('tris', m.tris(), '%.0f s' % (time.time() - t0)); cnt = {}
for f in m.faces: cnt[f['mat']] = cnt.get(f['mat'], 0) + len(f['p']) - 2
print(cnt)
k = pack(m, SIZE, max(2, 3 * SIZE // 1024), {'face': 1.9, 'eye': 1.6, 'neck': 1.0, 'skin': 1.0, 'skinflat': 1.0, 'brow': .5, 'shirt': 1.35, 'hung': 1.35, 'lining': .5, 'sole': .6, 'hair': 1.6, 'lock': 1.5, 'fleece': 1.1, 'cloth': .95, 'coat': 1.0, 'gold': 1.2, 'leather': .95, 'copper': 1.0, 'bark': 1.2, 'crystal': 2.4})
p = Paint(m, SIZE, 1.6, 1.4, 8, 32); print('texels a unit %.0f' % k, 'filled %.2f' % p.on.mean(), '%.0f s' % (time.time() - t0))
lum = lambda a: a @ np.array([.3, .55, .15])
def ramp(v, stops): xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [s[1][k] / 255 for s in stops]) for k in range(3)], 1)
SKIN = [(0, (92, 44, 32)), (.18, (134, 74, 52)), (.40, (186, 118, 86)), (.62, (219, 154, 118)), (.85, (240, 190, 154)), (1, (250, 214, 184))]
LX = p.light * .5 + .5; p.up = np.where(p.on_('fleece'), p.up, p.up)
def brush(q, stops, v, spec=.12): w = p.on_(q); a = ramp(np.clip(v, 0, 1), stops); p.D[w] = a[w]; p.Sp[w] = (a * spec)[w]
grain = .5 * (p.wob - .5) + .25 * (p.fine - .5)
brush('coat', [(0, (30, 17, 12)), (.3, (70, 41, 27)), (.55, (110, 68, 45)), (.8, (145, 96, 65)), (1, (180, 128, 92))], .16 + .46 * LX + 1.0 * grain + .20 * (noise(np.stack([p.P[:, 0] * 5 + p.wob * 1.5, p.P[:, 1] * 5, p.ZZ * .9], 1), 1.0, 44) - .5), .14)
brush('lining', [(0, (26, 24, 20)), (.5, (70, 66, 54)), (1, (112, 106, 88))], .2 + .4 * LX + grain, .05)
brush('cloth', [(0, (28, 24, 17)), (.4, (66, 57, 41)), (.7, (98, 86, 62)), (1, (132, 118, 88))], .10 + .5 * LX + .9 * grain, .05); brush('shirt', [(0, (70, 56, 36)), (.5, (134, 112, 76)), (1, (184, 160, 116))], .15 + .5 * LX + grain, .06)
brush('sole', [(0, (20, 18, 17)), (1, (84, 78, 72))], .1 + .5 * LX + grain, .08); p.gold(); p.leather(); p.copper(); p.bark(); p.crystal('crystal', 1.3)
d1, d2, ci = cells(p.Q * 1.0 + (p.fine[:, None] - .5) * .25, 6.5, 5); brush('fleece', [(0, (48, 48, 24)), (.35, (98, 99, 50)), (.65, (143, 145, 80)), (1, (192, 192, 128))], .14 + .42 * LX + .45 * (d2 - d1) + .35 * (ci - .5) + .4 * (p.fine - .5), .03)
def strands(q, wide, k_, sheen):
    su = p.X[:, 0] * k_ + p.wob * wide; hs = noise(np.stack([su, p.X[:, 1] * 1.6, su * 0], 1), 1.0, 3); h2 = noise(np.stack([su * 2.7, p.X[:, 1] * 2, su * 0], 1), 1.0, 8); b_ = np.exp(-((p.X[:, 1] - .42) / .22) ** 2)
    brush(q, [(0, (50, 18, 10)), (.25, (98, 39, 18)), (.5, (154, 69, 31)), (.75, (202, 108, 54)), (1, (238, 162, 96))], .04 + .30 * LX + .52 * (hs - .3) + .24 * (h2 - .5) + sheen * b_, .2)
# hair runs along v: fine lines, light bands
strands('hair', .6, 44, .16); strands('lock', .5, 9, .30)
X = p.X; w = p.on_('skin'); a = look_up(REN, X[w, 0], X[w, 1]); v = lum(a); p.D[w] = ramp(np.clip((v - .07) / .36, 0, 1) * .86 + .10 + .12 * (LX[w] - .5), SKIN); p.Sp[w] = .10
brush('neck', SKIN, .36 + .40 * LX + .12 * grain, .1); brush('skinflat', SKIN, .36 + .36 * LX + .1 * grain, .1)
# scars on the arms
w = p.on_('skin'); n_ = p.P[w] @ rot([1, .4, .2], 35).T; sc_ = ss(.93, .97, noise(n_ * [9, 1.2, 1.2], 1.0, 33)); p.D[w] = mix(p.D[w], c(236, 178, 150), sc_ * .5)
# one tone where head, neck and chest meet
brush('brow', SKIN, .655 + .05 * (p.wob - .5), .12)
nk = ss(5.80, 6.10, p.ZZ) * (np.abs(p.P[:, 0]) < .66) * (p.on_('skin') | p.on_('neck') | p.on_('skinflat')) * (1 - ss(6.62, 6.75, p.ZZ)); side_ = np.clip(np.abs(p.P[:, 0]) / .30, 0, 1); cords = np.exp(-((np.abs(p.P[:, 0]) - (.06 + .5 * np.clip(p.ZZ - 6.05, 0, .5))) / .035) ** 2) * (p.P[:, 1] > 0)
tone = ramp(np.clip(.66 - .07 * side_ - .20 * ss(6.26, 6.50, p.ZZ) + .07 * cords + .10 * (p.wob - .5), 0, 1), SKIN); p.D[:] = mix(p.D, tone, nk * .92)
# the picture itself, where a part knows its place on it
w = (X[:, 2] > .01) & ~p.on_('skin') & ~p.on_('face') & ~p.on_('neck') & ~p.on_('brow'); pic = look_up(CON, X[w, 0], X[w, 1]); t = np.clip(X[w, 2], 0, 1); p.D[w] = mix(p.D[w], pic, t); metal = np.isin(p.M[w], [p.mats.index(q) for q in ('gold', 'copper') if q in p.mats]); p.Sp[w] = mix(p.Sp[w], pic * np.where(metal, .7, .10)[:, None], t); p.H[w] = lum(pic) * 1.2
w = p.on_('hung'); p.D[w] = np.clip(p.D[w] * 1.08, 0, 1); p.G[w] = ss(.25, .75, lum(p.D[w])) * .55; p.Sp[w] = p.D[w] * .8
# seams and wear on the coat
w = p.on_('coat') & (X[:, 2] < .5); e = p.E / (1.6 * 1.9); hem = ss(.045, .055, e) * (1 - ss(.06, .072, e)); p.D[w] = mix(p.D, c(28, 15, 10), hem * .8)[w]; p.D[w] = mix(p.D, c(176, 122, 84), (1 - ss(.0, .02, e)) * .6)[w]; seam = lambda d: (1 - ss(.008, .016, np.abs(d))) * .8; bk_ = p.P[:, 1] < -.1; sm_ = np.maximum(np.where(bk_, np.maximum(seam(p.P[:, 0]) * (p.ZZ > 3.5), np.maximum(seam(p.ZZ - 5.72 + .1 * np.abs(p.P[:, 0])), seam(np.abs(p.P[:, 0]) - .45 + .05 * np.sin(p.ZZ * 3)) * (p.ZZ < 5.7))), 0), 0); p.D[w] = mix(p.D, c(30, 16, 11), sm_)[w]; ms = ss(.68, .78, fbm(p.Q, .9, 71) + .16 * np.clip(2.95 - p.ZZ, 0, 1)); p.D[w] = mix(p.D, mix(c(48, 60, 24), c(112, 128, 58), p.fine), ms * .75)[w]
own_ = lum(p.D)
def lift(v, r):  # how far each spot stands out from what surrounds it on the texture
    a = np.zeros((SIZE, SIZE)); b = a.copy(); a[p.on] = v; b[p.on] = 1; low = (blur(a, r) / (blur(b, r) + 1e-3))[p.on]; return np.clip((v - low) / (low + .08), -.5, .6)
# ---- the target picture, painted on from its four views ----
done = np.zeros(len(p.M))
if os.path.exists(work + '/turns/fit.npz') and 'plain' not in sys.argv:
    import views
    gj = json.load(open(work + '/art/gauntlet.json')); GV = np.array([v[:3] for v in gj['vertices']])
    tri = np.concatenate([np.array([[f['p'][0], f['p'][i], f['p'][i + 1]] for f in m.faces for i in range(1, len(f['p']) - 1)]), GV[np.array(gj['triangles'])]])
    twin = np.zeros(m.charts, bool)
    for f in m.faces:
        if f.get('copy'): twin[f['chart']] = True
    both_ = np.zeros((SIZE, SIZE))  # texture shared by a left and a right part
    for f in m.faces:
        if not f.get('copy') and twin[f['chart']]: q = f['px']; a, b = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0), np.ceil(q.max(0)).astype(int) + 2; both_[a[1]:b[1], a[0]:b[0]] = 1
    col, trust = views.paint(p.P.astype(float), p.N.astype(float), work, work + '/target.png', tri, both_[p.on])
    inner_ = p.on_('fleece') & (p.ZZ > 5.95) & (p.P[:, 1] < .30) & (np.abs(p.P[:, 0]) < .60) & (p.N[:, 0] * p.P[:, 0] + p.N[:, 1] * (p.P[:, 1] + .08) < -.02); trust[inner_] = 0
    trust[p.on_('crystal') | p.on_('face') | p.on_('eye') | p.on_('neck') | p.on_('lock')] = 0; trust[p.on_('skin')] = 0; col = np.clip(np.clip(col, 0, 1) ** .90 * 1.06, 0, 1)
    red = p.on_('hair') | p.on_('lock'); trust = np.where(red, trust * ss(.20, .32, col[:, 0] - col[:, 2]) * (1 - ss(.50, .58, col[:, 1] / (col[:, 0] + .01))), trust)  # the dark backdrop is not hair, nor is her skin
    dull = p.on_('coat') | p.on_('leather') | p.on_('cloth') | p.on_('lining') | p.on_('fleece') | p.on_('bark'); trust = np.where(dull, trust * (1 - ss(.02, .09, col[:, 2] - col[:, 0])), trust)  # nor are the crystals' glow and edges coat
    trust = np.where(p.on_('skin') & (np.abs(p.P[:, 0]) < 1.12), trust * ss(.24, .38, col @ np.array([.3, .55, .15])) * ss(.05, .11, col[:, 0] - col[:, 1]), trust)  # nor is the vest skin
    skin_ = p.on_('face') | p.on_('brow') | p.on_('neck') | p.on_('skinflat') | p.on_('skin'); near_ = skin_ | p.on_('fleece') | p.on_('shirt')
    if os.path.exists(work + '/cleaned.png'):  # the close-up of her head on his earlier sheet: over twice as sharp
        c2, w2 = views.closeup(p.P.astype(float), p.N.astype(float), work, tri); w2 = w2 * near_ * (1 - (p.on_('face') | p.on_('skin') | p.on_('neck'))) * (1 - (p.on_('neck') | p.on_('skinflat') | p.on_('skin')) * ss(5.80, 5.98, p.ZZ))
        w2 = np.where(skin_, w2 * (1 - ss(.24, .27, np.abs(p.P[:, 0])) * (1 - ss(.54, .62, c2[:, 1] / (c2[:, 0] + .01)))), w2)  # her old side hair hangs over the skin there
        for grp in (skin_, p.on_('fleece'), p.on_('shirt')):
            g = grp & (w2 > .6) & (trust > .6)
            if g.sum() > 100: c2[grp] = np.clip(c2[grp] * (.4 + .6 * col[g].mean(0) / c2[g].mean(0)), 0, 1)
        col = mix(col, c2, np.where(inner_, 0, w2)); w2 = np.where(inner_, 0, w2); trust = np.maximum(trust, w2)
    lum_ = col @ np.array([.3, .55, .15]); inner = p.on_('face') & (np.abs(p.P[:, 0]) < .25) & (p.ZZ < 6.885); hairy = 1 - ss(.56, .63, col[:, 1] / (col[:, 0] + .01)) * ss(.20, .32, lum_); trust = np.where(skin_ & ~inner & ~p.on_('skin'), trust * (1 - hairy), trust)
    L_ = col @ np.array([.3, .55, .15]); col[skin_] = np.clip(col * (np.clip(.60 / (L_ + .02), .6, 2.2) ** .45)[:, None], 0, 1)[skin_]  # the picture's own light, softened on skin
    for q in p.mats:  # my own brushes take on the target's tone, material by material
        w = p.on_(q); g = w & (trust > .8)
        if q in ('face', 'eye', 'neck', 'crystal') or g.sum() < 150: continue
        a, b = p.D[g], col[g]; p.D[w] = np.clip((p.D[w] - a.mean(0)) * np.clip(b.std(0) / (a.std(0) + .02), .5, 1.3) + b.mean(0), 0, 1)
    brow_hair = p.on_('hair') * (1 - ss(.24, .50, X[:, 1] + .16 * (p.fine - .5))) * ss(-.12, .12, p.P[:, 1]) * ss(6.62, 6.80, p.ZZ); trust = trust * (1 - brow_hair)  # what the picture shows there is the goggles
    trust = np.where(p.on_('fleece') & (p.ZZ > 6.02) & (p.P[:, 1] < .20), trust * ss(.88, 1.0, col[:, 1] / (col[:, 0] + .01)), trust)  # only green is fleece there
    trust[p.on_('leather') & (p.ZZ > 6.55)] = 0  # the strap and the tie: my own brush, they moved
    # all her hair: from his turnaround with hair
    zf_ = np.linspace(4.0, 7.6, 900); zs_ = np.array([small(np.array([0, 0, z]))[2] for z in zf_]); g = p.on_('hair') | p.on_('lock'); z_ = np.interp(p.ZZ[g], zs_, zf_); r_ = 1 + (1 / HEAD_SIZE - 1) * ss(6.0, 6.28, z_); a, b = hd_.hair_paint(work, views, np.c_[p.P[g, 0] / r_, (p.P[g, 1] + .08 * (1 - r_)) / r_, z_].astype(float), p.N[g].astype(float))
    a = np.clip(a ** .90 * 1.06, 0, 1); k_ = b > .8; o_ = p.D[g]; o_ = np.clip((o_ - o_.mean(0)) * np.clip(a[k_].std(0) / (o_.std(0) + .02), .5, 1.3) + a[k_].mean(0) * .92, 0, 1); p.D[g] = o_; col[g] = a; trust[g] = b; trust[p.on_('lock')] = 0; print('  hair from the turnaround: %.0f%%' % (100 * b.mean()))
    p.D = mix(p.D, col, trust); done = trust; w = trust > .5
    p.D[inner_] *= .62; g, k_ = p.on_('lock'), p.on_('hair') & (p.ZZ > 6.4); a, b = p.D[g], p.D[k_]; p.D[g] = np.clip((a - a.mean(0)) * np.clip(b.std(0) / (a.std(0) + .02), .6, 1.4) + b.mean(0) * [1.08, 1.05, 1.02], 0, 1)
    # her skin: from the turnaround; its shaved scalp becomes the red of her hair, so that the hairline is painted
    zf = np.linspace(5.8, 7.6, 400); zs = np.array([small(np.array([0, 0, z]))[2] for z in zf]); AT_ = p.P.astype(float).copy(); g = p.on_('face') | p.on_('neck') | p.on_('eye'); z_ = np.interp(p.ZZ[g], zs, zf); r_ = 1 + (1 / HEAD_SIZE - 1) * ss(6.0, 6.28, z_); AT_[g] = np.c_[p.P[g, 0] / r_, (p.P[g, 1] + .08 * (1 - r_)) / r_, z_]
    w = p.on_('eye'); p.D[w] = hd_.eye_paint(AT_[w], p.wob[w]); p.Sp[w] = .5
    w = p.on_('face'); q = AT_[w]; a, t = hd_.turn_paint(work, views, q, p.N[w].astype(float)); L_ = lum(a); cheek = (q[:, 1] > .25) & (q[:, 2] > 6.5) & (q[:, 2] < 6.72) & (np.abs(q[:, 0]) > .08) & (t > .9); tone0 = np.median(a[cheek], 0); up_l = (.58 / lum(tone0[None])[0]) ** .8; a, tone0 = np.clip(a * up_l, 0, 1), tone0 * up_l; print('  skin', tone0.round(2))
    a = mix(np.tile(tone0 * .9, (len(a), 1)), a, t); an_ = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 1] + .05)); roots = ss(-.024, .004, q[:, 2] - hd_.hairline(an_) + .022 * (p.fine[w] - .5)) * (1 - ss(74, 84, an_)); grey_ = (a[:, 0] - a[:, 2]) / (a[:, 0] + .01); by_ear = (1 - ss(-.02, .08, q[:, 1])) * ss(6.60, 6.68, q[:, 2]) * (1 - ss(.36, .43, grey_)) * (np.abs(q[:, 0]) < .40); scalp = (1 - ss(.27, .37, grey_)) * np.maximum(ss(7.05, 7.09, q[:, 2]), (1 - ss(.16, .24, q[:, 1])) * ss(6.55, 6.62, q[:, 2])) * (np.abs(q[:, 0]) < .335)
    a = mix(a, mix(c(84, 30, 15), c(150, 62, 30), p.fine[w]), np.clip(np.maximum(np.maximum(scalp, by_ear), roots), 0, 1)); p.D[w] = a; p.Sp[w] = .12
    bust = (p.on_('neck') | p.on_('skinflat') | p.on_('skin')) & (p.ZZ < 6.0) & (np.abs(p.P[:, 0]) < .64) & (p.ZZ > 5.6); arm_ = p.on_('skin') & ~bust; plain_ = lambda g: np.median(p.D[g & (lum(p.D) > .34)], 0)
    ref = tone0
    for g in (bust, arm_): r_ = np.clip(ref / plain_(g), .7, 1.45); print('  skin tone x', r_.round(2)); p.D[g] = np.clip(p.D[g] * r_, 0, 1)
    p.D[arm_] = p.D[arm_] * [.94, .86, .80]  # the arms lie in the light: as warm as her chest
    w = p.on_('neck') | (p.on_('skin') & (np.abs(p.P[:, 0]) < .66) & (p.ZZ > 5.5)); q = AT_[w]; a, t = hd_.turn_paint(work, views, q, p.N[w].astype(float)); a = np.clip(a * up_l, 0, 1); t = t * ss(5.85, 5.93, q[:, 2] - .25 * np.abs(q[:, 0]))
    base_ = tone0 * (1 + .07 * (p.wob[w] - .5) + .04 * (p.fine[w] - .5))[:, None]; a = mix(base_, a, t * .9); far_ = np.hypot(q[:, 0] / .42, np.where(q[:, 1] < 0, (q[:, 1] + .03) / .36, 0)); a = a * (1 - np.array([.42, .50, .52]) * ss(.72, 1.15, far_)[:, None] * ss(5.98, 6.08, q[:, 2])[:, None]); p.D[w] = a; p.Sp[w] = .12  # darker where it goes under the collar
    above = AT_[:, 2] - hd_.seam(np.degrees(np.arctan2(AT_[:, 0], AT_[:, 1] + .05))); chin_ = np.where(p.on_('face'), (1 - ss(.015, .10, above)) * (1 - ss(.20, .27, AT_[:, 1])), p.on_('neck') * ss(-.13, -.02, above)); p.D = mix(p.D, tone0 * [.80, .74, .71] * (1 + .06 * (p.wob - .5))[:, None], chin_)  # one shadow under the chin, over the line where head and neck meet
    metal = np.isin(p.M, [p.mats.index(q) for q in ('gold', 'bark') if q in p.mats])
    p.Sp[w] = mix(p.Sp, col * np.where(metal, .7, .16)[:, None], trust)[w]; p.H[w] = (col @ np.array([.3, .55, .15]) * 1.1)[w]; g = p.on_('hung') & w; p.D[g] = np.clip(p.D[g] * 1.12, 0, 1)
    print('painted from the target: %.0f%%' % (100 * trust.mean()), '%.0f s' % (time.time() - t0))
if 'plain' not in sys.argv:
    up_ = lift(own_, SIZE // 48); gr_ = noise(p.Q, 15, 91) - .5; gain = np.zeros(len(p.M)); grit = gain.copy()
    for q, a, b in (('hair', .22, .04), ('lock', .30, .05), ('leather', .5, .30), ('coat', .55, .32), ('lining', .5, .3), ('cloth', .55, .38), ('shirt', .45, .28), ('fleece', .75, .25), ('bark', .5, .25), ('gold', .35, .16), ('sole', .4, .3), ('skin', .10, .05), ('neck', .1, .05), ('skinflat', .1, .05), ('face', 0, .04), ('brow', 0, .05)): w = p.on_(q); gain[w] = a; grit[w] = b
    gain = np.where(p.on_('hair') & (p.P[:, 1] < -.42) & (p.ZZ < 6.6), .25, gain)  # the plait keeps its painted pattern
    p.D = np.clip(p.D * (1 + gain * up_ + grit * gr_)[:, None], 0, 1); p.H = p.H + .8 * gain * up_ + .5 * grit * gr_
ao = p.ao.copy(); soft = p.on_('face') | p.on_('neck') | p.on_('skin') | p.on_('skinflat') | p.on_('brow'); p.ao = np.where(p.on_('hung'), 1, np.where(soft, .45 + .55 * ao, np.where(X[:, 2] > .5, .35 + .65 * ao, ao))); open_ = np.maximum(nk, np.maximum(p.on_('brow') * 1.0, p.on_('face') * ss(6.86, 6.98, p.ZZ))); p.ao = p.ao * (1 - open_) + .93 * open_; p.ao = p.ao * (1 - done) + .97 * done; front_ = p.on_('hair') * (1 - ss(.24, .50, X[:, 1])) * ss(-.12, .12, p.P[:, 1]) * ss(6.62, 6.80, p.ZZ); p.ao = np.maximum(p.ao, .80) * front_ + p.ao * (1 - front_); p.ao = np.where(p.on_('face') | p.on_('neck') | p.on_('eye') | (p.on_('skin') & (np.abs(p.P[:, 0]) < .66) & (p.ZZ > 5.5)), .97, p.ao); p.finish(work + '/art/body', ('hung', 'crystal'), .34)
# ---- out ----
# her head against her body: size (1 = Raina's a quarter bigger), how far it is lifted, how wide the neck is (1 = as painted)
def grown(q, soft_):  # soft_: what is sewn to the body follows little by little
    k = ss(6.0, 6.28, q[2]) if soft_ else 1; o_ = np.array([0, -.08, 6.30]); return o_ + (q - o_) * (1 + (HEAD_SIZE - 1) * k) + np.array([0, 0, HEAD_UP * k])
tail_ = {id(f) for f in m.faces[AT['tail']:AT['goggles']]}
def fit_head(f):
    own = f.get('fn')
    if own is None or f.get('still'): return None
    return lambda q: grown(own(q), id(f) in tail_)
for f in m.faces:
    g = fit_head(f)
    if g is not None: f['fn'] = g
for f in m.faces:
    if 'final' in f: f['p'], f['n'] = f['final']
    if 'fn' not in f: continue
    fn, P0 = f['fn'], np.asarray(f['p'], float); nn = []
    for q, n in zip(P0, f['n']): J = np.stack([(fn(q + e) - fn(q - e)) / 2e-4 for e in np.eye(3) * 1e-4], 1); nn.append(unit(np.linalg.inv(J + np.eye(3) * 1e-6).T @ n))
    f['p'], f['n'] = np.array([fn(q) for q in P0]), np.array(nn)
# her parts by name, to lay over the turnaround (only for looking)
def part_of(i, f):  # (the tie and the plait are 'tail')
    for a, b in (('hair', 'lock'), ('lock', 'tail'), ('tail', 'strap'), ('strap', 'goggles'), ('goggles', 'end')):
        if AT[a] <= i < AT[b]: return a
    return f['mat'] if f['mat'] in ('face', 'eye', 'neck') else 'body'
json.dump([[part_of(i, f), [[round(float(x), 4) for x in q] for q in f['p']]] for i, f in enumerate(m.faces) if f['p'][:, 2].max() > 5.3 and abs(f['p'][:, 0]).max() < 1.3], open(work + '/art/parts.json', 'w'))
V, I, seen = [], [], {}
for f in m.faces:
    ids = []
    for q, n, x, wt in zip(f['p'], f['n'], f['px'], f['w']):
        k = tuple(np.round(np.r_[q, n, x / SIZE], 5))
        if k not in seen: b = np.argsort(-wt)[:4]; ww = wt[b] / wt[b].sum(); seen[k] = len(V); V.append([*map(float, k), [int(z) for z in b], [round(float(z), 4) for z in ww]])
        ids.append(seen[k])
    for i in range(1, len(ids) - 1): I.append([ids[0], ids[i], ids[i + 1]])
json.dump(dict(vertices=V, triangles=I), open(work + '/art/body.json', 'w')); print('verts, tris', len(V), len(I), '%.0f s' % (time.time() - t0))

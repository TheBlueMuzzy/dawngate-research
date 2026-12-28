# Luna's head (CGTrader, private: never in the public repo) takes Beryl's face. Her eyelids, lips, nose, brow and jaw were marked by eye on her own
# loops; his places come from targets.json (fit_head.py). Pass 1 moves the features, pass 2 sets the depth of cheeks and forehead. mayapy fit_luna.py <work folder>
import sys, json, numpy as np
W = sys.argv[1] + '/art/'; C = json.load(open(W + 'cand.json')); H = C['luna']; V = np.array(H['V']); J = json.load(open(W + 'targets.json')); T = np.array(J['T']); ok = np.array(J['ok'])
tri = np.array([t for f in H['F'] for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])

def front(V, x, z, back=False):  # depth of the foremost (or rearmost) skin at x, z
    a, b, c = (V[tri[:, i]] for i in range(3)); d = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2]); d = np.where(abs(d) < 1e-12, 1e-12, d)
    u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (z - a[:, 2])) / d; v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (x - a[:, 0]) * (b[:, 2] - a[:, 2])) / d
    k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    y = a[k, 1] + u[k] * (b[k, 1] - a[k, 1]) + v[k] * (c[k, 1] - a[k, 1]); return None if not k.any() else y.min() if back else y.max()

src, dst, tag = [], [], []
def put(s, t, name):  # one spot (both sides, unless it is on the middle line)
    for m in ((1, -1) if abs(s[0]) > 1e-4 else (1,)): src.append([m * s[0], s[1], s[2]]); dst.append([m * t[0], t[1], t[2]]); tag.append(name)

def share(p): L = np.r_[0, np.cumsum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, -1])))]; return L / L[-1]  # how far along its line each point is

def curve(hers, ids, name, out=0., T=T):  # her marked line against his spots, matched by length along the line; out = step off the edge when reading depth
    t = T[ids]; h = np.array(hers, float); f, g = share(t), share(h)
    for s, b in zip(np.c_[np.interp(f, g, h[:, 0]), np.interp(f, g, h[:, 1])], t):
        y = front(V, s[0], s[1] + out); put([s[0], b[1] if y is None else y, s[1]], b, name)

curve([(.197, 6.757), (.1854, 6.768), (.1735, 6.775), (.1574, 6.7796), (.141, 6.781), (.1237, 6.779), (.108, 6.773), (.0963, 6.7644), (.0868, 6.7537), (.0743, 6.7414)], [33, 246, 161, 160, 159, 158, 157, 173, 133], 'upper lid', .004)
curve([(.197, 6.757), (.189, 6.7485), (.1807, 6.7428), (.1705, 6.7388), (.1562, 6.7357), (.141, 6.7345), (.126, 6.7352), (.1125, 6.7371), (.1, 6.739), (.0892, 6.74), (.0743, 6.7414)], [33, 7, 163, 144, 145, 153, 154, 155, 133], 'lower lid', -.004)
curve([(.235, 6.845), (.185, 6.868), (.135, 6.872), (.085, 6.862), (.045, 6.845)], [70, 63, 105, 66, 107], 'brow top')
curve([(.232, 6.822), (.19, 6.842), (.14, 6.848), (.09, 6.838), (.05, 6.825)], [46, 53, 52, 65, 55], 'brow low')
curve([(.0985, 6.481), (.0916, 6.4865), (.0797, 6.4943), (.0678, 6.5014), (.0548, 6.5074), (.0405, 6.5121), (.0251, 6.5147), (.0132, 6.5121), (0, 6.5088)], [61, 185, 40, 39, 37, 0], 'upper lip')
curve([(.0985, 6.481), (.0904, 6.4729), (.0797, 6.4646), (.0655, 6.4551), (.0512, 6.448), (.0346, 6.4416), (.018, 6.4392), (0, 6.4387)], [61, 146, 91, 181, 84, 17], 'lower lip')
part = [(78, 78), (191, 95), (80, 88), (81, 178), (82, 87), (13, 14)]; closed = T.copy()  # the mouth stays shut: one line for both lips
for u, w in part: closed[u] = (T[u] + T[w]) / 2
curve([(.0952, 6.4784), (.0773, 6.4772), (.0572, 6.4812), (.0429, 6.4857), (.031, 6.4884), (.018, 6.4879), (0, 6.4855)], [u for u, _ in part], 'mouth line', .003, closed)
for i, x, z in ((129, .066, 6.615), (64, .0635, 6.600), (98, .052, 6.577)): put([x, front(V, x, z) or T[i, 1], z], T[i], 'nose wing')

# middle line: the same turning points on both side views
Z = np.arange(6.30, 7.0, .002); P = np.array([front(V, 0, z) or np.nan for z in Z])
def turn(lo, hi, pick): k = (Z >= lo) & (Z <= hi); i = pick(P[k]); return Z[k][i], P[k][i]
hers = dict(bridge=turn(6.70, 6.84, np.nanargmin), tip=turn(6.56, 6.66, np.nanargmax), under=turn(6.525, 6.56, np.nanargmin), upper=turn(6.492, 6.518, np.nanargmax), lower=turn(6.450, 6.478, np.nanargmax), fold=turn(6.40, 6.45, np.nanargmin), chin=turn(6.32, 6.39, np.nanargmax))
his = dict(bridge=(6.771, .428), tip=(6.607, .500), under=(6.542, .441), upper=(6.517, .453), lower=(6.445, .438), fold=(6.402, .414), chin=(6.350, .413))
for k in hers: print('%-7s hers %.3f %.3f  his %.3f %.3f' % (k, *hers[k], *his[k])); put([0, hers[k][1], hers[k][0]], [0, his[k][1], his[k][0]], 'middle')
for z, y in ((6.838, .443), (6.915, .434), (6.987, .420), (6.690, .451), (6.649, .478)):
    zs = np.interp(z, [6.607, 6.771, 7.262], [hers['tip'][0], hers['bridge'][0], 7.262]); put([0, front(V, 0, zs), zs], [0, y, z], 'middle')
put([0, front(V, 0, 6.318), 6.313], [0, .385, 6.290], 'middle')
put([0, front(V, 0, 6.597), 6.597], [0, .490, 6.580], 'nose tip'); y = front(V, .032, 6.595); put([.032, y, 6.595], [.042, y - .037, 6.579], 'nose tip')  # his tip hangs lower and hides the nostrils

# jaw edge in the front view: hers at the matching height
jaw = np.array([(.045, 6.320), (.10, 6.342), (.157, 6.380), (.205, 6.420), (.243, 6.461), (.271, 6.510), (.285, 6.560)])
for i in [i for i in J['oval'] if T[i, 0] > .02 and 6.29 < T[i, 2] < 6.55]:
    z = np.interp(T[i, 2], [6.29, 6.402, 6.475, 6.607], [6.313, hers['fold'][0], 6.486, hers['tip'][0]]); x = np.interp(z, jaw[:, 1], jaw[:, 0])
    k = np.hypot(V[:, 0] - x, V[:, 2] - z) < .03; y = V[k, 1].max() if k.any() else .15; put([x, y, z], [T[i, 0], y, T[i, 2]], 'jaw')

# skull and neck: his outline in the front and side views, at the same heights
ring = lambda z, w: V[abs(V[:, 2] - z) < w]
for z, w in ((7.20, .200), (7.14, .254), (7.08, .290), (7.00, .310), (6.92, .317), (6.85, .319), (6.24, .240), (6.16, .262)): q = ring(z, .022); q = q[q[:, 0].argmax()]; put([q[0], q[1], z], [w, q[1], z], 'skull')
for z, y in ((7.24, -.142), (7.16, -.256), (7.08, -.318), (7.00, -.353), (6.92, -.367), (6.84, -.370), (6.76, -.353), (6.68, -.324), (6.60, -.285), (6.52, -.245), (6.44, -.245), (6.36, -.256), (6.28, -.273)): put([0, front(V, 0, z, True), z], [0, y, z], 'skull')
for z, y in ((7.24, .171), (7.20, .245), (7.16, .296), (7.12, .336), (7.08, .376), (7.04, .398)): put([0, front(V, 0, z), z], [0, y, z], 'skull')
put([0, 0, 7.262], [0, 0, 7.262], 'skull')

def warp(s, d, soft):  # the smoothest move that carries the spots along
    s, i = np.unique(np.round(s, 5), axis=0, return_index=True); d = d[i]; n = len(s); soft = np.full(n, soft) if np.ndim(soft) == 0 else soft[i]; M = np.zeros((n + 4, n + 4)); M[:n, :n] = np.diag(soft) - np.linalg.norm(s[:, None] - s[None], axis=2); M[:n, n] = M[n, :n] = 1; M[:n, n + 1:] = s; M[n + 1:, :n] = s.T
    w = np.linalg.solve(M, np.r_[d, np.zeros((4, 3))]); return lambda q: q - np.linalg.norm(q[:, None] - s[None], axis=2) @ w[:n] + w[n] + q @ w[n + 1:]
S_, D_, tag = np.array(src, float), np.array(dst, float), np.array(tag); one = warp(S_, D_ - S_, np.where(np.char.startswith(tag, 'brow'), .035, .01))  # the brow may give a little: no pinches
N = one(V); base = one(S_)
for k in dict.fromkeys(tag): j = tag == k; print('%-10s %2d spots, moved %.3f, still off by %.4f' % (k, j.sum(), np.linalg.norm(D_[j] - S_[j], axis=1).mean(), np.linalg.norm(base[j] - D_[j], axis=1).mean()))

# pass 2: depth only, where the skin has no line to mark (cheeks, forehead, chin sides); the features stay
s2, d2 = [], []
for i in range(468):
    if ok[i] and i not in J['oval'] and .05 < abs(T[i, 0]) < .27 and (abs(T[i, 0]) > .10 or not 6.58 < T[i, 2] < 6.80) and np.hypot(D_[:, 0] - T[i, 0], D_[:, 2] - T[i, 2]).min() > .022:
        y = front(N, T[i, 0], T[i, 2])
        if y is not None: s2.append([T[i, 0], y, T[i, 2]]); d2.append(np.clip(T[i, 1] - y, -.04, .04))
d2 = np.array(d2); print('cheek and forehead spots %d, depth added: mean %.3f, most %.3f' % (len(d2), d2.mean(), abs(d2).max()))
two = warp(np.r_[base, s2], np.r_[np.zeros((len(base), 3)), np.c_[0 * d2, d2, 0 * d2]], .05); N = two(N); move = lambda q: two(one(q)); E = []

# pass 3 has parts, chosen by name: brow (his pick, on its own), nose, ears, jaw, cheeks (jaw and cheeks: tried, he liked them better without)
DO = set((sys.argv[2] if len(sys.argv) > 2 else 'brow,nose,ears').split(',')); NAME = sys.argv[3] if len(sys.argv) > 3 else 'lunafit'
# chin, jaw, cheekbones, nose bridge and ears, from outlines traced on his pictures (across, height)
FRONT = np.array([(0, 6.304), (.05, 6.312), (.10, 6.336), (.15, 6.375), (.19, 6.415), (.23, 6.44)])  # chin and jaw against the neck
NEAR = np.array([(.161, 6.299), (.086, 6.299), (.022, 6.314), (-.074, 6.359), (-.159, 6.418), (-.207, 6.471), (-.239, 6.535)])  # the same edge in his 3/4 view
FAR = np.array([(.340, 6.599), (.3265, 6.556), (.305, 6.503), (.284, 6.439), (.262, 6.386), (.236, 6.332), (.198, 6.306), (.161, 6.295)])  # far cheek and chin in his 3/4 view
def turned(P, a): c, s = np.cos(a), np.sin(a); return np.c_[P[:, 0] * c + P[:, 1] * s, P[:, 1] * c - P[:, 0] * s, P[:, 2]]
def nearest(p, line):  # closest place on a traced line
    a, d = line[:-1], np.diff(line, axis=0); k = np.clip(((p - a) * d).sum(1) / (d * d).sum(1), 0, 1); q = a + d * k[:, None]; return q[np.linalg.norm(q - p, axis=1).argmin()]
def edge(N, a, line, across):  # going down each column: where the jaw ends and the neck shows behind it
    P = turned(N, a); out = []
    for u in across:
        last = None
        mid_ = np.interp(u, *(line if line[0, 0] < line[-1, 0] else line[::-1]).T)
        for z in np.arange(mid_ + .055, 6.24, -.004):
            y = front(P, u, z)
            if last is not None and (y is None or y < last[1] - .02): out.append(last); break
            if y is not None: last = (u, y, z)
    return np.array(out)
held = np.isin(tag, ['middle']) & (S_[:, 2] > 6.43)  # nose and lips on the middle line stay too
anchor = move(S_[held | np.isin(tag, ['upper lid', 'lower lid', 'upper lip', 'lower lip', 'mouth line', 'nose wing', 'nose tip', 'brow top', 'brow low', 'skull'])]); mirror = lambda p, d: ([p, p * [-1, 1, 1]], [d, d * [-1, 1, 1]])
for turn_ in range(5 if 'jaw' in DO else 0):
    ps, ds = [], []
    for a, line, across in ((0, FRONT, np.arange(.0, .20, .025)), (np.radians(27.4), NEAR, np.arange(.14, -.22, -.03))):
        c, s = np.cos(a), np.sin(a); e = edge(N, a, line, across); miss = []
        for u, y, z in e:
            q = nearest(np.array([u, z]), line); du = q[0] - u; miss.append(np.hypot(du, q[1] - z)); p = np.array([u * c - y * s, u * s + y * c, z]); i, j = mirror(p, np.array([du, 0, q[1] - z]) if a == 0 else np.array([0, np.clip(du / s, -.05, .05), q[1] - z]) * .7); ps += i; ds += j  # the 3/4 view never changes the width
        print('round %d, view %2.0f: jaw edge off by %.4f, most %.4f' % (turn_, np.degrees(a), np.mean(miss), np.max(miss)))
    a = np.radians(27.4); c, s = np.cos(a), np.sin(a); P = turned(N, a); miss = []
    for z in np.arange(6.32, 6.60, .03):
        k = np.where(abs(P[:, 2] - z) < .016)[0]; i = k[P[k, 0].argmax()]; du = np.interp(P[i, 2], FAR[::-1, 1], FAR[::-1, 0]) - P[i, 0]; miss.append(abs(du)); i, j = mirror(N[i], np.array([du * c, du * s, 0])); ps += i; ds += j
    print('         far cheek and chin off by %.4f' % np.mean(miss))
    for z, w in ((6.46, .250), (6.50, .268), (6.555, .285)):  # width at the jaw corner
        k = np.where((abs(N[:, 2] - z) < .02) & (N[:, 1] < .30))[0]; i = k[N[k, 0].argmax()]; i, j = mirror(N[i], np.array([w + (N[i, 2] - z) * .37 - N[i, 0], 0, 0])); ps += i; ds += j
    for y, z in ((.34, 6.299), (.30, 6.301), (.26, 6.303), (.22, 6.305), (.19, 6.306)):  # flat underneath, well back to the neck
        k = np.where((abs(N[:, 1] - y) < .03) & (abs(N[:, 0]) < .004) & (N[:, 2] < 6.36) & (N[:, 2] > 6.24))[0]
        if len(k): i = k[abs(N[k, 1] - y).argmin()]; ps.append(N[i]); ds.append(np.array([0, 0, z - N[i, 2]]))
    for z, y in ((6.22, .149), (6.15, .128)): o = front(N, 0, z); ps.append(np.array([0, o, z])); ds.append(np.array([0, y - o, 0]))
    for x, z, y in ((0, 6.375, .420), (0, 6.350, .423), (0, 6.330, .416), (0, 6.314, .402), (.05, 6.360, .417), (.05, 6.335, .409), (.05, 6.322, .396), (.09, 6.370, .392), (.09, 6.350, .378)):  # the chin rolls under, round and broad
        o = front(N, x, z)
        if o is not None and abs(y - o) < .06: i, j = mirror(np.array([x, o, z]), np.array([0, y - o, 0])); ps += i; ds += j
    N = warp(np.r_[anchor, ps], np.r_[0 * anchor, ds], .02)(N)
ps, ds = [], []
def push(x, z, d):  # a thumb on the clay
    while front(N, x, z) is None: x -= .004
    p = np.array([x, front(N, x, z), z]); i, j = mirror(p, np.array(d, float)); ps.extend(i); ds.extend(j)
if 'cheeks' in DO: push(.225, 6.675, (.010, .008, .002)); push(.262, 6.675, (.009, .002, 0)); push(.195, 6.555, (0, .002, 0)); push(.245, 6.555, (.003, .002, 0))  # cheekbone; the cheek below stays full, like his
if 'jaw' in DO: push(.262, 6.475, (.004, 0, -.002)); push(.05, 6.350, (0, 0, 0)); push(0, 6.340, (0, 0, 0)); push(.09, 6.365, (0, 0, 0))  # jaw corner; the chin stays
if 'jaw' not in DO:
    for x, z in ((.10, 6.70), (.18, 6.70), (.25, 6.70), (.20, 6.55), (.26, 6.50), (.10, 6.40), (.05, 6.34), (.17, 6.42)): push(x, z, (0, 0, 0))  # cheeks, jaw and chin stay
for x, z, d in ((.055, 6.812, .013), (.10, 6.826, .017), (.15, 6.836, .017), (.20, 6.836, .013), (.235, 6.825, .008)): push(x, z, (0, d, 0))  # brow bone, stronger
for x, z in ((.07, 6.782), (.10, 6.792), (.15, 6.796), (.20, 6.785), (.05, 6.92), (.13, 6.93), (.21, 6.92)): push(x, z, (0, 0, 0))  # sockets and forehead stay
for z, x, wide in () if 'nose' not in DO else ((6.775, .030, .006), (6.74, .022, .010), (6.70, .022, .012), (6.66, .024, .012), (6.63, .028, .010), (6.74, .050, .007), (6.70, .050, .011), (6.66, .055, .011)): push(x, z, (wide, 0, 0))  # nose bridge
for z in (6.78, 6.74, 6.70, 6.66, 6.61): ps.append(np.array([0, front(N, 0, z), z])); ds.append(np.zeros(3))
ps.append(np.array([0, front(N, 0, 6.822), 6.822])); ds.append(np.array([0, .007, 0]))
anchor = move(S_[(held & (S_[:, 2] < 6.80)) | np.isin(tag, ['upper lid', 'lower lid', 'upper lip', 'lower lip', 'mouth line', 'nose wing', 'nose tip', 'skull'])])
N = warp(np.r_[anchor, ps], np.r_[0 * anchor, ds], .01)(N)
k = np.clip((abs(N[:, 0]) - .312) / .020, 0, 1) * (N[:, 2] > 6.54) * (N[:, 2] < 6.84) * (abs(N[:, 1] + .02) < .10); k = (k * k * (3 - 2 * k))[:, None]
ring_ = [set() for _ in N]
for q in H['F']:
    for a_, b_ in zip(q, q[1:] + q[:1]): ring_[a_].add(b_); ring_[b_].add(a_)
soften = ('jaw' in DO) * np.clip((6.405 - N[:, 2]) / .03, 0, 1) * np.clip((N[:, 2] - 6.26) / .02, 0, 1) * (N[:, 1] > .10)
for _ in range(4): N = N + (soften * .5)[:, None] * (np.array([N[list(s)].mean(0) for s in ring_]) - N)  # smooth the roll of the chin
if 'ears' in DO: N = N + k * (np.c_[N[:, 0], -.025 + (N[:, 1] + .02) * 1.25, 6.6885 + (N[:, 2] - 6.6925) * 1.09] - N)  # ears as big as his
rim = move(S_[np.char.endswith(tag, 'lid')])
for side in (1, -1):  # eyeballs stay round: sized with the eye opening, then set back until every bit of eyelid lies in front of them
    pair = [np.array(e['V']) for e in H['E'] if np.mean([p[0] for p in e['V']]) * side > 0]; F = [e['F'] for e in H['E'] if np.mean([p[0] for p in e['V']]) * side > 0]
    q = np.concatenate(pair); c = (q.min(0) + q.max(0)) / 2; R = (q[:, 0].max() - q[:, 0].min()) / 2; f = c + [0, R, 0]; m = move(np.array([f, f + [.05, 0, 0], f - [.05, 0, 0]])); sc = np.linalg.norm(m[1] - m[2]) / .1; o = m[0] - [0, R * sc, 0]; r = R * sc
    e = rim[rim[:, 0] * side > 0]; mid = e.mean(0); lids = []
    for p in e:  # the skin just outside the eye opening
        for step in (.003, .008, .014, .020):
            u = (p - mid)[[0, 2]]; x, z = p[[0, 2]] + u / np.linalg.norm(u) * step; y = front(N, x, z)
            if y is not None and np.hypot(x - o[0], z - o[2]) < r * .97: lids.append([x, y, z])
    lids = np.array(lids); reach = np.sqrt((r + .0015) ** 2 - (lids[:, 0] - o[0]) ** 2 - (lids[:, 2] - o[2]) ** 2); back = max(0, (o[1] + reach - lids[:, 1]).max()); print('eye size x%.2f, radius %.3f, set back %.4f' % (sc, r, back))
    for p, g in zip(pair, F): E.append(dict(V=((p - c) * sc + o - [0, back, 0]).round(5).tolist(), F=g))
C[NAME] = dict(V=N.round(5).tolist(), F=H['F'], E=E, face=H['face']); json.dump(C, open(W + 'cand.json', 'w'))

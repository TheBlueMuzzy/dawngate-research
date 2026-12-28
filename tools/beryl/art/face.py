# Her face, modelled on the loops of Muzzy's wireframe: rings round the eye and the mouth, the nose, then cheek, jaw, brow and skull.
# Every point: (across, height, forward) in game units, her left/right half; mirrored at the end. mayapy face.py <work folder> writes art/face.json
import sys, json, numpy as np

ball = lambda x, z: .374 - (10 if x > .142 else 7) * (x - .142) ** 2 - 9 * (z - 6.756) ** 2  # how far forward the eyeball reaches
P = {}
def ring(name, pts, start=0):
    for i, p in enumerate(pts): P['%s%d' % (name, i + start)] = p
# ---- the eye: 0 = inner corner, 1-5 upper lid, 6 = outer corner, 7-11 lower lid ----
lid = [(.084, 6.737), (.104, 6.7605), (.128, 6.776), (.152, 6.781), (.180, 6.775), (.205, 6.762), (.224, 6.750), (.205, 6.743), (.180, 6.733), (.152, 6.7285), (.125, 6.731), (.102, 6.734)]
ring('i', [(x + (.152 - x) * .03, z + (6.754 - z) * .10, ball(x, z) - .012) for x, z in lid])  # the lid's thickness, going in to the eyeball
ring('e', [(x, z, ball(x, z) + .009) for x, z in lid])
fold = [(.074, 6.735), (.094, 6.768), (.122, 6.790), (.152, 6.797), (.186, 6.790), (.216, 6.772), (.240, 6.751), (.214, 6.732), (.183, 6.720), (.150, 6.714), (.118, 6.717), (.093, 6.726)]
ring('f', [(x, z, y) for (x, z), y in zip(fold, (.362, .372, .376, .376, .366, .333, .287, .331, .362, .3745, .3745, .368))])
ring('g', [(.058, 6.738, .376), (.080, 6.782, .397), (.115, 6.808, .409), (.155, 6.825, .404), (.200, 6.826, .379), (.238, 6.800, .321), (.257, 6.756, .256), (.236, 6.721, .298), (.193, 6.700, .346), (.148, 6.692, .368), (.106, 6.698, .373), (.076, 6.715, .374)])
ring('h', [(.037, 6.748, .404), (.047, 6.794, .426), (.088, 6.832, .431), (.150, 6.859, .412), (.212, 6.873, .361), (.257, 6.833, .272), (.279, 6.765, .220), (.263, 6.700, .242), (.222, 6.668, .302), (.165, 6.652, .350), (.112, 6.657, .371), (.070, 6.686, .386)])
# ---- the mouth: 0 = middle of the upper lip, 4 = corner, 8 = middle of the lower lip ----
ring('l', [(0, 6.4745, .442), (.030, 6.4770, .441), (.060, 6.4765, .427), (.086, 6.4745, .401), (.110, 6.471, .376), (.086, 6.4725, .400), (.060, 6.4735, .425), (.030, 6.4742, .439), (0, 6.4718, .440)])
ring('m', [(0, 6.498, .457), (.028, 6.503, .4575), (.060, 6.499, .442), (.090, 6.487, .409), (.116, 6.471, .372), (.088, 6.456, .405), (.060, 6.445, .434), (.030, 6.441, .449), (0, 6.440, .4515)])
ring('n', [(0, 6.514, .448), (.024, 6.522, .448), (.060, 6.513, .430), (.095, 6.491, .398), (.126, 6.470, .363), (.092, 6.443, .391), (.062, 6.426, .414), (.030, 6.419, .4245), (0, 6.417, .4255)])
ring('o', [(0, 6.533, .437), (.026, 6.538, .4375), (.066, 6.529, .417), (.110, 6.506, .385), (.147, 6.470, .347), (.110, 6.423, .377), (.071, 6.399, .399), (.033, 6.392, .409), (0, 6.390, .410)])
ring('p', [(0, 6.553, .440), (.026, 6.555, .437), (.066, 6.556, .410), (.126, 6.530, .372), (.170, 6.472, .322), (.128, 6.406, .357), (.082, 6.376, .392), (.037, 6.363, .411), (0, 6.361, .4135)])
ring('q', [(.102, 6.585, .391), (.150, 6.556, .355), (.196, 6.474, .283), (.150, 6.392, .329), (.096, 6.350, .378), (.044, 6.332, .403), (0, 6.329, .406)], 2)
ring('r', [(.112, 6.620, .384), (.172, 6.590, .338), (.222, 6.478, .224), (.174, 6.383, .272), (.112, 6.333, .345), (.052, 6.305, .380), (0, 6.299, .376)], 2)
# ---- the nose: rows from the root down; a = middle, b = ridge, c = side, d = where it meets the cheek ----
for k, row in {1: [(0, 6.757, .4255), (.017, 6.757, .422)], 2: [(0, 6.705, .443), (.019, 6.703, .439), (.041, 6.700, .413)], 3: [(0, 6.660, .472), (.020, 6.658, .465), (.042, 6.655, .429), (.066, 6.650, .388)],
               4: [(0, 6.622, .499), (.024, 6.620, .488), (.048, 6.618, .447), (.073, 6.615, .394)], 5: [(0, 6.589, .5025), (.024, 6.586, .492), (.060, 6.584, .443), (.080, 6.585, .396)], 6: [(0, 6.568, .485), (.019, 6.569, .479), (.052, 6.563, .434), (.072, 6.566, .403)]}.items():
    for c, p in zip('abcd', row): P['N%d%s' % (k, c)] = p
P['N1c'] = P.pop('h0'); P['N2d'] = P.pop('h11'); AL = {'h0': 'N1c', 'h11': 'N2d'}
# ---- between the brows, forehead ----
P.update(g_0=(0, 6.797, .438), g_1=(.021, 6.796, .4375), b0=(0, 6.845, .4435), b1=(.028, 6.848, .443), b2=(.060, 6.856, .440)); AL['g_2'] = 'h1'
FH = [(0, 6.920, .4345), (.035, 6.920, .434), (.072, 6.922, .430), (.114, 6.928, .421), (.166, 6.936, .397), (.226, 6.940, .346), (.279, 6.928, .262), (.302, 6.922, .168), (.314, 6.922, .068), (.319, 6.922, -.030), (.316, 6.920, -.130), (.278, 6.920, -.245), (.180, 6.920, -.330), (0, 6.920, -.366)]
ring('F', FH)
# ---- cheek and side of the face, two columns back to the ear; jaw edge; under the jaw; neck ----
P.update(k1=(.222, 6.572, .271), A1=(.296, 6.862, .184), B1=(.299, 6.782, .170), C1=(.297, 6.700, .172), D1=(.280, 6.622, .172), E1=(.263, 6.550, .160), G1=(.246, 6.468, .135),
         A2=(.313, 6.862, .072), B2=(.311, 6.785, .066), C2=(.305, 6.700, .066), D2=(.294, 6.620, .062), J2=(.277, 6.545, .038), J3=(.259, 6.452, .050), J4=(.227, 6.394, .116), J5=(.171, 6.344, .212), J6=(.108, 6.311, .292), J7=(.054, 6.291, .335), J8=(0, 6.288, .335),
         A3=(.320, 6.862, -.030), B3=(.314, 6.785, -.030), C3=(.305, 6.700, -.035), D3=(.294, 6.620, -.045), T2=(.254, 6.530, -.050), T3=(.223, 6.450, -.020), T4=(.200, 6.368, .030), T5=(.184, 6.290, .075), T6=(.130, 6.274, .128), T7=(.068, 6.268, .156), T8=(0, 6.268, .166),
         A4=(.316, 6.850, -.130), B4=(.308, 6.780, -.130), C4=(.292, 6.700, -.130), D4=(.280, 6.610, -.120), T1=(.250, 6.520, -.110), A5=(.290, 6.840, -.248), B5=(.284, 6.770, -.245), C5=(.265, 6.690, -.225), D5=(.240, 6.600, -.200), U1=(.212, 6.510, -.170),
         A6=(.180, 6.835, -.338), B6=(.175, 6.765, -.330), C6=(.162, 6.685, -.300), D6=(.146, 6.595, -.262), V1=(.128, 6.505, -.225), A7=(0, 6.835, -.373), B7=(0, 6.765, -.362), C7=(0, 6.685, -.327), D7=(0, 6.595, -.285), W1=(0, 6.505, -.245))
low = {'T8': (0, .140), 'T7': (.068, .130), 'T6': (.130, .100), 'T5': (.190, .045), 'T4': (.222, -.020), 'T3': (.228, -.075), 'T1': (.220, -.140), 'U1': (.195, -.180), 'V1': (.125, -.220), 'W1': (0, -.236)}  # one ring of neck
for k, (x, y) in low.items(): P['z' + k] = (x, 6.150 if k in ('T8', 'T7', 'T6', 'T5') else 6.19, y)
rows = 5  # the skull: from the forehead's row up to the crown
for r in range(1, rows):
    t = np.pi / 2 * r / rows
    for j, (x, z, y) in enumerate(FH): P['S%d_%d' % (r, j)] = (x * np.cos(t) * (1 - .05 * np.sin(t) ** 2), 6.92 + .342 * np.sin(t), .0 + y * np.cos(t))
P['TOP'] = (0, 7.262, 0)
Q = []
def quad(*n): Q.append([AL.get(k, k) for k in n])
def band(a, b, ks, close=False):
    ks = list(ks); [quad(a + str(i), a + str(j), b + str(j), b + str(i)) for i, j in zip(ks, ks[1:] + ks[:1] if close else ks[1:])]
for a, b in ('ie', 'ef', 'fg', 'gh'): band(a, b, range(12), True)
for a, b in ('lm', 'mn', 'no', 'op'): band(a, b, range(9))
band('p', 'q', range(2, 9)); band('q', 'r', range(2, 9))
for r in range(3, 6):
    for a, b in ('ab', 'bc', 'cd'): quad('N%d%s' % (r, a), 'N%d%s' % (r, b), 'N%d%s' % (r + 1, b), 'N%d%s' % (r + 1, a))
for a, b in ('ab', 'bc', 'cd'): quad('N2' + a, 'N2' + b, 'N3' + b, 'N3' + a)
quad('N1a', 'N1b', 'N2b', 'N2a'); quad('N1b', 'N1c', 'N2c', 'N2b'); quad('N1c', 'N2d', 'N2c')
quad('N6a', 'N6b', 'p1', 'p0'); quad('N6b', 'N6c', 'p2', 'p1'); quad('N6c', 'N6d', 'p2'); quad('N6d', 'N5d', 'q2', 'p2'); quad('N5d', 'N4d', 'r2', 'q2'); quad('N4d', 'N3d', 'h10', 'r2'); quad('N3d', 'h11', 'h10')
quad('g_0', 'g_1', 'N1b', 'N1a'); quad('g_1', 'g_2', 'N1c', 'N1b'); quad('b0', 'b1', 'g_1', 'g_0'); quad('b1', 'b2', 'g_2', 'g_1'); quad('b2', 'h2', 'g_2')
line = ['b0', 'b1', 'b2', 'h2', 'h3', 'h4', 'h5', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7']
for i in range(13): quad(line[i], line[i + 1], 'F%d' % (i + 1), 'F%d' % i)
quad('r2', 'h10', 'h9', 'r3'); quad('r3', 'h9', 'h8', 'k1'); quad('r3', 'k1', 'r4'); quad('r4', 'k1', 'E1', 'G1'); quad('k1', 'h8', 'D1', 'E1'); quad('h8', 'h7', 'C1', 'D1'); quad('h7', 'h6', 'B1', 'C1'); quad('h6', 'h5', 'A1', 'B1')
for a, b in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)):
    for u, v in ('AB', 'BC', 'CD'): quad(u + str(a), u + str(b), v + str(b), v + str(a))
quad('D1', 'D2', 'J2', 'E1'); quad('E1', 'J2', 'J3', 'G1'); quad('G1', 'J3', 'J4', 'J5'); quad('r4', 'G1', 'J5', 'r5')
for i in (5, 6, 7): quad('r%d' % i, 'J%d' % i, 'J%d' % (i + 1), 'r%d' % (i + 1))
quad('D2', 'D3', 'T2', 'J2'); quad('D3', 'D4', 'T1', 'T2'); quad('D4', 'D5', 'U1', 'T1'); quad('D5', 'D6', 'V1', 'U1'); quad('D6', 'D7', 'W1', 'V1')
for i in range(2, 8): quad('J%d' % i, 'T%d' % i, 'T%d' % (i + 1), 'J%d' % (i + 1))
neck = ['T8', 'T7', 'T6', 'T5', 'T4', 'T3', 'T1', 'U1', 'V1', 'W1']; quad('T3', 'T2', 'T1')
for a, b in zip(neck, neck[1:]): quad(a, b, 'z' + b, 'z' + a)
for j in range(13):
    for r in range(rows - 1): quad(*('F%d' % j, 'F%d' % (j + 1)) if r == 0 else ('S%d_%d' % (r, j), 'S%d_%d' % (r, j + 1)), 'S%d_%d' % (r + 1, j + 1), 'S%d_%d' % (r + 1, j))
    quad('S%d_%d' % (rows - 1, j), 'S%d_%d' % (rows - 1, j + 1), 'TOP')
EAR = [(-.040, 6.822), (-.082, 6.803), (-.110, 6.755), (-.106, 6.690), (-.080, 6.627), (-.040, 6.576), (.002, 6.562), (.028, 6.585), (.036, 6.640), (.034, 6.700), (.022, 6.757), (-.004, 6.803)]
mid = (-.035, 6.695)
for r, (size, out) in enumerate([(.72, -.030), (.97, -.006), (1.0, .004), (.90, .009), (.80, -.012), (.64, .000), (.46, -.026)]):
    pts = []
    for i, (y, z) in enumerate(EAR):
        in_ = .020 * (r > 4) + .012 * (r > 5); y, z = mid[0] + in_ + (y - mid[0]) * size, mid[1] - .4 * in_ + (z - mid[1]) * size
        head = np.interp(z, [6.56, 6.62, 6.70, 6.785, 6.862], [.284, .294, .305, .313, .319]); flare = np.clip((.036 - y) / .146, 0, 1)
        pts.append((head + flare * np.interp(z, [6.56, 6.60, 6.68, 6.76, 6.82], [.020, .040, .062, .072, .058]) + out + (.006 if i in (8, 9) and r in (2, 3) else 0), z, y))
    ring('y%d_' % r, pts)
P['ymid'] = (.302, 6.682, -.006)
for r in range(6): band('y%d_' % r, 'y%d_' % (r + 1), range(12), True)
for i in range(0, 12, 2): quad('y6_%d' % i, 'y6_%d' % (i + 1), 'y6_%d' % ((i + 2) % 12), 'ymid')
# ---- both halves as one mesh ----
names = sorted({k for q in Q for k in q}); lost = set(P) - set(names); print('points not used:', sorted(lost)[:12]); V, ID = [], {}
for s in (1, -1):
    for k in names:
        x, z, y = P[k]
        if s < 0 and x == 0: ID[k, s] = ID[k, 1]; continue
        ID[k, s] = len(V); V.append((x * s, y, z))
V = np.array(V, float); F = [[ID[k, 1] for k in q] for q in Q] + [[ID[k, -1] for k in q[::-1]] for q in Q]
def one_way(F):
    E = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    F = [list(f) for f in F]; flip = {}
    for s in range(len(F)):
        if s in flip: continue
        flip[s] = False; todo = [s]; part = [s]
        while todo:
            i = todo.pop(); f = F[i]
            for a, b in zip(f, f[1:] + f[:1]):
                pair = E[min(a, b), max(a, b)]
                if len(pair) > 2: print('an edge with', len(pair), 'faces')
                for k, d in pair:
                    if k != i and k not in flip: flip[k] = flip[i] ^ (d == (a < b)); todo.append(k); part.append(k)
        mid_ = np.mean([V[a] for k in part for a in F[k]], 0); turned = lambda k: F[k][::-1] if flip[k] else F[k]
        if sum(np.dot(V[f[0]] - mid_, np.cross(V[f[j]] - mid_, V[f[j + 1]] - mid_)) for f in map(turned, part) for j in range(1, len(f) - 1)) < 0:
            for k in part: flip[k] = not flip[k]
    return [f[::-1] if flip[i] else f for i, f in enumerate(F)]
F = one_way(F)
def halve(V, F):  # one step of Catmull-Clark: each face into four, smooth
    fp = np.array([V[f].mean(0) for f in F]); E = {}; n = len(V)
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append(i)
    ek = {e: n + i for i, e in enumerate(E)}; ep = np.array([(V[a] + V[b] + fp[fs].sum(0)) / (2 + len(fs)) if len(fs) == 2 else (V[a] + V[b]) / 2 for (a, b), fs in E.items()])
    fs_, es_, rim = [[] for _ in range(n)], [[] for _ in range(n)], [[] for _ in range(n)]
    for i, f in enumerate(F): [fs_[a].append(i) for a in f]
    for (a, b), fs in E.items():
        m = (V[a] + V[b]) / 2; es_[a].append(m); es_[b].append(m)
        if len(fs) == 1: rim[a].append(m); rim[b].append(m)
    vp = np.array([(V[i] * 2 + sum(rim[i])) / (2 + len(rim[i])) if rim[i] else (fp[fs_[i]].mean(0) + 2 * np.mean(es_[i], 0) + (len(fs_[i]) - 3) * V[i]) / len(fs_[i]) for i in range(n)])
    m = n + len(E); G = [[f[j], ek[min(f[j], f[(j + 1) % len(f)]), max(f[j], f[(j + 1) % len(f)])], m + i, ek[min(f[j - 1], f[j]), max(f[j - 1], f[j])]] for i, f in enumerate(F) for j in range(len(f))]
    return np.r_[vp, ep, fp], G
odd = {}
for f in F:
    for a, b in zip(f, f[1:] + f[:1]): odd[a, b] = odd.get((a, b), 0) + 1
print('edges used twice the same way (should be 0):', sum(v > 1 for v in odd.values()))
def through(V):  # the smooth surface has to go THROUGH the points: move the cage until it does
    C = V.copy()
    for _ in range(12): C += .8 * (V - halve(C, F)[0][:len(V)])
    return C
# ---- volumes: 468 spots found on his front AND three-quarter picture give real depth (facepoints.json, page read3d.html) ----
def volumes(V):
    J = json.load(open(sys.argv[1] + '/art/facepoints.json')); K = 175.8; A, B = np.array(J['front'])[:468], np.array(J['q'])[:468]
    px = lambda P, x0, x1: (x0 + P[:, 0] * 244 - (244 - (x1 - x0)) // 2, 218 + P[:, 1] * 244)
    (u, v), (uq, _) = px(A, 4, 172), px(B, 170, 334); x, z = (87.8 - u) / K, 6.3 + (422 - v) / K; t = np.radians(27.4)
    two = (246.2 - uq) / K / np.sin(t) - x / np.tan(t); g = -A[:, 2]; a, b = np.polyfit(g, two, 1); g = a * g + b  # from two pictures: true but shaky; the reader's own: smooth
    near = np.exp(-((x[:, None] - x) ** 2 + (z[:, None] - z) ** 2) / 2 / .05 ** 2); y = g + near @ (two - g) / near.sum(1)
    line = np.array([10, 151, 9, 8, 168, 6, 197, 195, 5, 4, 1, 164, 0, 17, 18, 200, 199, 175]); x = x - x[line].mean()
    X, Z, Y = np.r_[x, -x], np.r_[z, z], np.r_[y, y]  # both halves count for each other
    def front(M, px_, pz_):  # how far forward the model is at a place, seen from the front
        d = (M[:, 0] - px_) ** 2 + (M[:, 2] - pz_) ** 2; k = np.argsort(d)[:14]; k = k[M[k, 1] > M[k, 1].max() - .03]; w = 1 / (d[k] + 1e-6); return (w * M[k, 1]).sum() / w.sum()
    M = halve(halve(through(V), F)[0], halve(V, F)[1])[0]; M0 = M
    o = np.argsort(z[line]); prof = np.array([front(M, 0, h) for h in z[line][o]]); shift = lambda h: np.interp(h, z[line][o], prof - y[line][o])  # the middle line stays on his side view
    Y = Y + shift(Z); skip = {1, 2, 98, 97, 326, 327, 13, 14, 78, 308, 82, 312, 87, 317, 81, 311, 178, 402, 80, 310, 88, 318, 191, 415, 95, 324, 94, 19, 20, 250, 60, 290, 75, 305, 59, 289, 166, 392, 79, 309, 238, 458, 239, 459, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109, 242, 462, 141, 370, 125, 354, 44, 274, 241, 461, 237, 457}
    keep = np.array([(i % 468) not in skip for i in range(936)]); X, Z, Y = X[keep], Z[keep], Y[keep]
    for turn in range(4):
        cur = np.array([front(M, a_, b_) for a_, b_ in zip(X, Z)]); d = Y - cur
        if turn in (0, 3): print('volume still off, average %.4f, worst %.4f' % (np.abs(d).mean(), np.abs(d).max()))
        if turn == 0:
            for name, x0, x1, z0, z1 in (('forehead side', .15, .27, 6.88, 6.99), ('brow', .05, .22, 6.80, 6.87), ('eye', .09, .21, 6.72, 6.79), ('cheekbone', .15, .29, 6.62, 6.72), ('beside nose', .08, .15, 6.58, 6.68), ('beside mouth', .13, .25, 6.44, 6.56), ('jaw', .10, .24, 6.30, 6.42), ('lips', 0, .11, 6.43, 6.52)):
                k = (np.abs(X) > x0) & (np.abs(X) < x1) & (Z > z0) & (Z < z1); print('  %-14s should move %+.3f' % (name, d[k].mean() if k.any() else 0))
        L = np.c_[X, cur, Z]; D2 = ((V[:, None] - L[None]) ** 2).sum(2); w = np.exp(-D2 / 2 / .028 ** 2) + 1e-4 * np.exp(-D2 / 2 / .06 ** 2) + 1e-30
        wide = np.exp(-D2 / 2 / .055 ** 2) + 1e-30; go = (w @ d) / w.sum(1) * (1 - rolled) + (wide @ d) / wide.sum(1) * rolled
        move = .85 * go * np.clip((.17 - np.sqrt(D2.min(1))) / .14, 0, 1) * mask
        if turn == 0: k = (np.abs(X) > .07) & (np.abs(X) < .22) & (Z > 6.725) & (Z < 6.79); lidd = d[k].mean(); print('  lids and eyeball together %+.4f' % lidd)
        move = move * np.clip((.31 - np.abs(V[:, 0])) / .09, 0, 1)
        if turn: move *= 1 - rolled
        move = np.where(lids > 0, move * (1 - lids) + lids * (lidd if turn == 0 else 0), move); V = V.copy(); V[:, 1] += move; M = halve(halve(through(V), F)[0], halve(V, F)[1])[0]
    return V, lidd
loose = {ID[k, s] for k in names for s in (1, -1) if k[0] == 'y'}; mask = np.array([0. if i in loose else 1. for i in range(len(V))])
lids = np.zeros(len(V)); rolled = np.zeros(len(V))
for k in names:
    for s in (1, -1):
        if k[1:].strip('_').isdigit(): rolled[ID[k, s]] = dict(l=1, m=1, n=1, o=1, p=1, q=1, r=.9, k=.8, f=1, g=1, h=1, b=1, F=.8, S=.6).get(k[0], 0)
        if k[0] == 'N': rolled[ID[k, s]] = 1
for k in names:
    for s in (1, -1):
        if k[0] in 'ie' and k[1:].isdigit(): lids[ID[k, s]] = 1
        if k[0] == 'f' and k[1:].isdigit(): lids[ID[k, s]] = .95
V, eye = volumes(V); C = through(V)
S1, G1 = halve(C, F); S2, G2 = halve(S1, G1); print('points %d, faces %d, triangles as a game mesh %d; the smooth surface misses the points by %.4f at worst' % (len(V), len(F), sum(len(f) - 2 for f in F), np.abs(S1[:len(V)] - V).max()))
print('eyes move', round(float(eye), 4)); json.dump(dict(eye=float(eye), V=V.round(5).tolist(), F=F, S=S2.round(5).tolist(), G=G2), open(sys.argv[1] + '/art/face.json', 'w'))

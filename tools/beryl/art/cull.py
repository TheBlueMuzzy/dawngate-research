# Takes out the triangles nobody ever sees: mayapy cull.py <work folder>   (after body.py or shape.py; writes body.json again)
# She is looked at from 26 directions, gauntlets on. A triangle stays if any look sees it, if it is too small to tell,
# or if it touches one that is seen (a ring of safety for when she moves).
import sys, json, time, numpy as np
work = sys.argv[1]; t0 = time.time(); b, g = (json.load(open(work + '/art/%s.json' % n)) for n in ('body', 'gauntlet')); nb, nt = len(b['vertices']), len(b['triangles'])
P = np.array([v[:3] for v in b['vertices']] + [v[:3] for v in g['vertices']], float); T = np.array(b['triangles'] + [[i + nb for i in t] for t in g['triangles']])
Q = 110; seen, drawn = np.zeros(len(T), bool), np.zeros(len(T), bool)
ways = [np.array([x, y, z], float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
for w in ways:
    w = w / np.linalg.norm(w); u = np.cross(w, [0, 0, 1.0]) if abs(w[2]) < .99 else np.array([1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(u, w)
    X, Y, Z = P @ u * Q, P @ v * Q, P @ w; X -= X.min() - 1; Y -= Y.min() - 1; buf = np.full((int(Y.max()) + 3, int(X.max()) + 3), -99.0); who = np.full(buf.shape, -1)
    A, B, C = X[T], Y[T], Z[T]; D = (A[:, 1] - A[:, 0]) * (B[:, 2] - B[:, 0]) - (B[:, 1] - B[:, 0]) * (A[:, 2] - A[:, 0]); lo = np.ceil(np.stack([A.min(1), B.min(1)], 1)).astype(int); hi = np.floor(np.stack([A.max(1), B.max(1)], 1)).astype(int) + 1
    for i in np.where((np.abs(D) > 1e-6) & (hi > lo).all(1))[0]:
        a, c, z, d = A[i], B[i], C[i], D[i]; gx = np.arange(lo[i, 0], hi[i, 0])[None] - a[0]; gy = np.arange(lo[i, 1], hi[i, 1])[:, None] - c[0]
        s = (gx * (c[2] - c[0]) - gy * (a[2] - a[0])) / d; r = ((a[1] - a[0]) * gy - (c[1] - c[0]) * gx) / d; k = (s >= 0) & (r >= 0) & (s + r <= 1)
        if not k.any(): continue
        drawn[i] = True; dz = z[0] + s * (z[1] - z[0]) + r * (z[2] - z[0]); box = (slice(lo[i, 1], hi[i, 1]), slice(lo[i, 0], hi[i, 0])); k &= dz > buf[box]; buf[box][k] = dz[k]; who[box][k] = i
    seen[np.unique(who[who >= 0])] = True
place = {}; ids = np.array([place.setdefault(tuple(p), len(place)) for p in np.round(P, 3)])[T]; near = np.zeros(len(place), bool); near[ids[seen]] = True
lips = (np.abs(P[T] - [0, .41, 6.466]) < [.14, .07, .03]).all((1, 2))  # the strip behind her lips closes a gap too thin to be seen here
keep = (seen | ~drawn | lips | near[ids].any(1))[:nt]; new = [t for t, k in zip(b['triangles'], keep) if k]; use = sorted({i for t in new for i in t}); to = {i: k for k, i in enumerate(use)}
json.dump(dict(vertices=[b['vertices'][i] for i in use], triangles=[[to[i] for i in t] for t in new]), open(work + '/art/body.json', 'w'))
print('body triangles %d -> %d, with gauntlets %d; never seen on the gauntlets: %d; %.0f s' % (nt, len(new), len(new) + len(T) - nt, (~seen & drawn & ~near[ids].any(1))[nt:].sum(), time.time() - t0))

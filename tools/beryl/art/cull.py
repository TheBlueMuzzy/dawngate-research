# Takes out the triangles nobody ever sees: mayapy cull.py <work folder>   (after body.py or shape.py; writes body.json again)
# She is looked at standing still from 26 directions, and in her movements from 10, gauntlets on. (Only standing still is
# not enough: the vest under her arm was cut away and showed as a tear when the arm went up.) A triangle stays if any
# look sees it, if it is too small to tell, or if it touches one that is seen (a ring of safety).
import sys, json, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
Q = 110
MOVES = [('run', .2), ('run', .7), ('q_attack', .3), ('q_attack', .5), ('basic_attack', .5), ('basic2_attack', .5), ('w_attack', .5), ('e_attack', .5), ('r_attack', .5), ('r_attack', .8), ('stunned', .5), ('flail', .5), ('death', .4), ('death', 1), ('highemote_loop', .5), ('victory_idle1', .5)]
def look(a):  # one look: which triangles are drawn, which seen
    P, T, w = a; w = np.array(w, float); w = w / np.linalg.norm(w); u = np.cross(w, [0, 0, 1.0]) if abs(w[2]) < .99 else np.array([1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(u, w); seen, drawn = np.zeros(len(T), bool), np.zeros(len(T), bool)
    X, Y, Z = P @ u * Q, P @ v * Q, P @ w; X -= X.min() - 1; Y -= Y.min() - 1; buf = np.full((int(Y.max()) + 3, int(X.max()) + 3), -99.0); who = np.full(buf.shape, -1)
    A, B, C = X[T], Y[T], Z[T]; D = (A[:, 1] - A[:, 0]) * (B[:, 2] - B[:, 0]) - (B[:, 1] - B[:, 0]) * (A[:, 2] - A[:, 0]); lo = np.ceil(np.stack([A.min(1), B.min(1)], 1)).astype(int); hi = np.floor(np.stack([A.max(1), B.max(1)], 1)).astype(int) + 1
    for i in np.where((np.abs(D) > 1e-6) & (hi > lo).all(1))[0]:
        a, c, z, d = A[i], B[i], C[i], D[i]; gx = np.arange(lo[i, 0], hi[i, 0])[None] - a[0]; gy = np.arange(lo[i, 1], hi[i, 1])[:, None] - c[0]
        s = (gx * (c[2] - c[0]) - gy * (a[2] - a[0])) / d; r = ((a[1] - a[0]) * gy - (c[1] - c[0]) * gx) / d; k = (s >= 0) & (r >= 0) & (s + r <= 1)
        if not k.any(): continue
        drawn[i] = True; dz = z[0] + s * (z[1] - z[0]) + r * (z[2] - z[0]); box = (slice(lo[i, 1], hi[i, 1]), slice(lo[i, 0], hi[i, 0])); k &= dz > buf[box]; buf[box][k] = dz[k]; who[box][k] = i
    seen[np.unique(who[who >= 0])] = True; return seen, drawn
def matrix(t):
    x, y, z, w = np.array(t[3:7]) / np.linalg.norm(t[3:7]); M = np.eye(4)
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * t[7:10]; M[:3, 3] = t[:3]; return M
if __name__ == '__main__':
    work = sys.argv[1]; t0 = time.time(); b, g = (json.load(open(work + '/art/%s.json' % n)) for n in ('body', 'gauntlet')); nb, nt = len(b['vertices']), len(b['triangles']); V = b['vertices'] + g['vertices']
    P = np.array([v[:3] for v in V], float); T = np.array(b['triangles'] + [[i + nb for i in t] for t in g['triangles']])
    J = np.array([v[8] if isinstance(v[8], list) else [v[8], 0, 0, 0] for v in V]); W = np.array([v[9] if len(v) > 9 else [1, 0, 0, 0] for v in V], float)
    S, R = json.load(open(work + '/art/poses.json')), json.load(open(work + '/src/sculptor.json')); at = [S['bones'].index(n) for n in R['bones']]; ib = [np.array(m).reshape(4, 4).T for m in R['ib']]; H = np.c_[P[:, 0], P[:, 2], -P[:, 1], np.ones(len(P))]
    def moved(name, f):
        A = next(a for a in S['animations'] if a['name'] == 'sculptor_' + name)['frames']; F = A[round(f * (len(A) - 1))]['bones']; G = {}
        def world(i):
            if i not in G: G[i] = (world(S['parents'][i]) if S['parents'][i] >= 0 else np.eye(4)) @ matrix(F[i])
            return G[i]
        M = np.array([world(at[i]) @ ib[i] for i in range(len(ib))]); q = (np.einsum('vkij,vj->vki', M[J], H)[..., :3] * W[..., None]).sum(1); return np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    ways = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]; few = [(x, y, z) for x, y, z in ways if z == 0] + [(0, 0, 1), (0, 1, 1)]
    jobs = [(P, T, w) for w in ways] + [(moved(*m), T, w) for m in MOVES for w in few]; seen, drawn = np.zeros(len(T), bool), np.zeros(len(T), bool)
    with ProcessPoolExecutor(6) as pool:
        for s, d in pool.map(look, jobs, chunksize=4): seen |= s; drawn |= d
    place = {}; ids = np.array([place.setdefault(tuple(p), len(place)) for p in np.round(P, 3)])[T]; near = np.zeros(len(place), bool); near[ids[seen]] = True
    lips = (np.abs(P[T] - [0, .41, 6.466]) < [.14, .07, .03]).all((1, 2))  # the strip behind her lips closes a gap too thin to be seen here
    keep = (seen | ~drawn | lips | near[ids].any(1))[:nt]; new = [t for t, k in zip(b['triangles'], keep) if k]; use = sorted({i for t in new for i in t}); to = {i: k for k, i in enumerate(use)}
    json.dump(dict(vertices=[b['vertices'][i] for i in use], triangles=[[to[i] for i in t] for t in new]), open(work + '/art/body.json', 'w'))
    print('body triangles %d -> %d, with gauntlets %d; seen itself %d; never seen on the gauntlets: %d; %d looks, %.0f s' % (nt, len(new), len(new) + len(T) - nt, seen[:nt].sum(), (~seen & drawn & ~near[ids].any(1))[nt:].sum(), len(jobs), time.time() - t0))

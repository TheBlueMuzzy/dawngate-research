# Beryl's hair for the game: the shape of the bought 'Free Hair' (private file) with few triangles, moved from its own skull onto hers.
# mayapy hair_low.py <private work folder> <head_low.json> <out.json> [rings] [sides]
import sys; sys.path.insert(0, 'C:/Games/Beryl-Dev/art/heads/py')
import bpy, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W, HEAD, OUT = sys.argv[1:4]; ROWS, SIDES = int(sys.argv[4]) if len(sys.argv) > 4 else 7, int(sys.argv[5]) if len(sys.argv) > 5 else 6
H = json.load(open(W + '/../heads/cgtrader/freehair.json')); L = json.load(open(HEAD)); top = max(v[2] for v in H['heand']['V'])
place = lambda V: np.array(V, float) * [-1, -1, 1] + [0, -.3, 7.262 - top]
a, b = place(H['heand']['V']), np.array(L['V']); own = BVHTree.FromPolygons([Vector(v) for v in a], H['heand']['F']); hers = BVHTree.FromPolygons([Vector(v) for v in b], L['T'])
C = Vector((0, 0, 6.86)); A, B = [], []
def outer(t, d):  # the outermost place along a direction
    p, last = C, None
    for _ in range(8):
        q = t.ray_cast(p, d)[0]
        if q is None or (q - C).length > .60: break
        last = q; p = q + d * .002
    return last
for e in np.radians((-12, 5, 22, 40, 58, 75, 90)):
    for t in np.radians(np.arange(0, 360, 20) if e < 1.5 else [0]):
        if e < .2 and abs(np.sin(t)) > .85: continue  # the ears
        d = Vector((np.cos(e) * np.sin(t), np.cos(e) * np.cos(t), np.sin(e))); p, q = outer(own, d), outer(hers, d)
        if p and q: A.append(p[:]); B.append(q[:])
A, B = np.array(A), np.array(B); far = lambda q: np.linalg.norm(q[:, None] - A[None], axis=2); n = len(A); K = np.zeros((n + 4, n + 4)); K[:n, :n] = far(A) - .01 * np.eye(n); K[:n, n:] = np.c_[np.ones(n), A]; K[n:, :n] = K[:n, n:].T; w = np.linalg.solve(K, np.r_[B - A, np.zeros((4, 3))])
move = lambda q: q + far(q) @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]
def closer(q, k=.62):  # the locks lie closer to her head than on the bought one
    out = []
    for p in q:
        d = Vector(p) - C; r = d.length; s = outer(hers, d.normalized()) if d.normalized().z > -.30 else None
        if s is not None: t = (s - C).length; r = t + (r - t) * (k if r > t else 1)
        out.append((C + d.normalized() * r)[:])
    return np.array(out)
print('skull to skull: %d places, moved %.3f on average, %.3f at most' % (n, np.linalg.norm(B - A, axis=1).mean(), np.linalg.norm(B - A, axis=1).max())); locks = []
for name in H:
    if not name.lower().startswith('hair'): continue
    V = move(place(H[name]['V'])).reshape(-1, 25, 36, 3)
    for Q in V:
        mid = Q.mean(1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; r = Q[12] - mid[12]; ax = np.linalg.svd(r, full_matrices=False)[2][0]; i, j = int((r @ ax).argmax()), int((r @ ax).argmin())
        h = SIDES // 2; f, g = (j - i) % 36, (i - j) % 36; col = [round(i + f * k / h) % 36 for k in range(h)] + [round(j + g * k / h) % 36 for k in range(h)]
        tail = '.' not in name; want = s[-1] * np.linspace(0, 1, ROWS) ** (1.25 if tail else 1); P = np.stack([np.stack([np.interp(want, s, Q[:, c, x]) for x in range(3)], 1) for c in col], 1); locks.append([tail, P, float(np.ptp(r @ ax))])
tie = move(place(H['h']['V'])); T0 = tie.mean(0); out = []
for i, (tail, P, wide) in enumerate(locks):
    if tail:
        if i == 5: continue  # a wire, not a lock
        P = T0 + (P - T0) * .80; P = P + [0, .035, 0]
        for k in range(ROWS - 1):  # every lock has body: at least this thick across, also where the bought one is a thread
            c_ = P[k].mean(0); u, s_, vt = np.linalg.svd(P[k] - c_, full_matrices=False); need = np.array([.075, .042]) * (1, 1.1, 1, 1, .9, .55)[min(k, 5)]; have = np.array([np.ptp((P[k] - c_) @ vt[j]) for j in (0, 1)]); g_ = np.maximum(1, need / np.maximum(have, 1e-4)); P[k] = c_ + sum(((P[k] - c_) @ vt[j])[:, None] * vt[j] * g_[j] for j in (0, 1))
        P[0] = T0 + [0, .03, 0] + (P[1].mean(0) - T0) * .05 + (P[1] - P[1].mean(0)) * .7  # a full bundle at the tie
    else:
        P = closer(P.reshape(-1, 3)).reshape(P.shape)
        if i in (7, 10, 11, 12, 14):  # the strands before her ears hang down to the jaw, as in his picture
            k = np.clip((6.88 - P[..., 2]) / .36, 0, 1.1); P[..., 2] -= (.20 if i in (10, 11) else .12) * k ** 1.3; P[..., 0] += np.sign(P[..., 0]) * .020 * k
        if i in (13, 15): k = np.clip((7.0 - P[..., 2]) / .36, 0, 1); P[..., 1] += .085 * k  # her ears are free
        if i in (8, 9):  # Muzzy's picture shows her forehead: these two end under the goggles' strap
            z = P.mean(1)[:, 2]; end = np.interp(-7.075, -z, np.arange(len(z))); at = np.linspace(0, end, ROWS); lo = np.clip(at.astype(int), 0, len(z) - 2); fr = (at - lo)[:, None, None]; P = P[lo] * (1 - fr) + P[lo + 1] * fr
    out.append(dict(tail=bool(tail), P=P.round(4).tolist()))
    if i == 14: out.append(dict(tail=False, P=(P[:, ::-1] * [-1, 1, 1]).round(4).tolist()))  # and the slim strand at her right temple also at her left
cu = [np.array(q, float) for q in ((.150, 7.11), (.156, 7.03), (.150, 6.965), (.128, 6.91), (.098, 6.87))]; curl = []
for k, (x, z) in enumerate(cu):  # the curl on her forehead
    h = hers.ray_cast(Vector((x, 1, z)), Vector((0, -1, 0)))[0]; w_ = (.020, .024, .021, .014, .001)[k]; curl.append([[x + w_ * np.cos(t), h.y + .016 + .5 * w_ * np.sin(t), z + .3 * w_ * np.cos(t)] for t in np.radians((0, 90, 180, 270))])
out.append(dict(tail=False, P=np.array(curl).round(4).tolist())); locks = out
hh = T0 + [0, .035, 0] + (tie - T0) * .9; json.dump(dict(locks=locks, tie=[hh.mean(0).round(4).tolist(), hh.min(0).round(4).tolist(), hh.max(0).round(4).tolist()]), open(OUT, 'w'))
al = np.concatenate([np.array(l['P']).reshape(-1, 3) for l in locks]); print('locks', len(locks), 'triangles', sum((len(l['P']) - 1) * len(l['P'][0]) * 2 for l in locks), 'box', al.min(0).round(2), al.max(0).round(2), 'tie', hh.mean(0).round(3), np.ptp(hh, axis=0).round(3))

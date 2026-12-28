# The downloaded quad head (Blender Human Base Meshes, CC0) becomes Beryl's: the same 468 spots were found on her render (herpoints.json) and on
# Muzzy's front picture (facepoints.json); one smooth warp takes every spot to its place, the skull follows his outline. mayapy fit_head.py <work folder>
import sys, json, numpy as np
W = sys.argv[1] + '/art/'; K = 175.8; C = json.load(open(W + 'cand.json')); H = C['realistic female']; V = np.array(H['V'])
h = json.load(open(W + 'herpoints.json')); A = np.array(h['A']); src = np.array([p or [9, 9, 9] for p in h['on']]); P = np.array(json.load(open(W + 'facepoints.json'))['front'])[:468]
ok = src[:, 0] < 5
tx = (87.8 - (4 + P[:, 0] * 244 - 38)) / K; tz = 6.3 + (422 - (218 + P[:, 1] * 244)) / K
d = np.hypot(src[:, None, 0] + src[None, :, 0], src[:, None, 2] - src[None, :, 2]) + 2 * np.abs(src[:, None, 1] - src[None, :, 1]); mir = d.argmin(1); ok &= mir[mir] == np.arange(468)
inner = [(13, 14), (82, 87), (81, 178), (80, 88), (191, 95), (312, 317), (311, 402), (310, 318), (415, 324)]
line = np.array([10, 151, 9, 8, 168, 6, 197, 195, 5, 4, 1, 164, 0, 17, 18, 200, 199, 175]); tx -= tx[line].mean()
# depth: hers is known; the difference between the two readings says how his face differs (the reader's own bias falls away)
a = np.polyfit(-A[ok, 2], src[ok, 1], 1)[0]; ty = src[:, 1] + a * (A[:, 2] - P[:, 2])
hz = np.array([6.987, 6.915, 6.838, 6.801, 6.771, 6.738, 6.708, 6.679, 6.649, 6.612, 6.585, 6.542, 6.516, 6.426, 6.407, 6.376, 6.342, 6.316]); prof = np.array([.420, .434, .443, .438, .428, .432, .443, .456, .478, .499, .496, .441, .452, .434, .418, .411, .412, .392])  # his side view, middle line
o = np.argsort(tz[line]); mid = lambda z: np.interp(z, tz[line][o], (np.interp(tz[line], hz[::-1], prof[::-1]) - ty[line])[o]); ty = ty + mid(tz)
sm = lambda q, s: (q + s * q[mir]) / 2  # left and right agree
S0 = np.c_[sm(src[:, 0], -1), sm(src[:, 1], 1), sm(src[:, 2], 1)]; T0 = np.c_[sm(tx, -1), sm(ty, 1), sm(tz, 1)]
oval = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
for u, w in inner: m_ = (T0[u] - S0[u] + T0[w] - S0[w]) / 2; T0[u], T0[w] = S0[u] + m_, S0[w] + m_
deep = ok.copy(); deep[oval] = False
D = (T0 - S0)[ok]; print('spots used %d; they move on average %.3f, most %.3f' % (ok.sum(), np.linalg.norm(D, axis=1).mean(), np.linalg.norm(D, axis=1).max()))
json.dump(dict(T=T0.tolist(), ok=ok.tolist(), oval=oval), open(W + 'targets.json', 'w'))  # his 468 spots in 3D, used by fit_luna.py
s_, t_ = [], []  # skull and neck: his outline in the front and side views, at the same heights
def hers(z, f): k = np.abs(V[:, 2] - z) < .022; return V[k][f(V[k])]
for z, w in ((7.20, .200), (7.14, .254), (7.08, .290), (7.00, .310), (6.92, .317), (6.85, .319), (6.36, .225), (6.28, .236)):
    p = hers(z, lambda q: q[:, 0].argmax())
    for s in (1, -1): s_.append([s * p[0], p[1], z]); t_.append([s * w, p[1], z])
for z, y in ((7.24, -.142), (7.16, -.256), (7.08, -.318), (7.00, -.353), (6.92, -.367), (6.84, -.370), (6.76, -.353), (6.68, -.324), (6.60, -.285), (6.52, -.245), (6.44, -.245), (6.36, -.256), (6.28, -.273)):
    q = V[(np.abs(V[:, 2] - z) < .03) & (np.abs(V[:, 0]) < .03)]; s_.append([0, q[:, 1].min(), z]); t_.append([0, y, z])
for z, y in ((7.24, .171), (7.20, .245), (7.16, .296), (7.12, .336), (7.08, .376), (7.04, .398)):
    q = V[(np.abs(V[:, 2] - z) < .02) & (np.abs(V[:, 0]) < .03)]; s_.append([0, q[:, 1].max(), z]); t_.append([0, y, z])
s_.append([0, 0, 7.262]); t_.append([0, 0, 7.262]); s_, t_ = np.array(s_), np.array(t_)
def warp(src, dst, soft):  # smoothest move that takes src to dst (a little slack, so noise in the spots does not dent her)
    n = len(src); M = np.zeros((n + 4, n + 4)); R = np.linalg.norm(src[:, None] - src[None], axis=2); M[:n, :n] = -R + soft * np.eye(n); M[:n, n] = M[n, :n] = 1; M[:n, n + 1:] = src; M[n + 1:, :n] = src.T
    w = np.linalg.solve(M, np.r_[dst - (0 if dst.ndim == 1 else 0), np.zeros(4)]); return lambda q: -np.linalg.norm(q[:, None] - src[None], axis=2) @ w[:n] + w[n] + q @ w[n + 1:]
soft = float(sys.argv[2]) if len(sys.argv) > 2 else .12
fs = []
for ax in range(3):
    k = deep if ax == 1 else ok; a_, b_ = np.r_[S0[k], s_], np.r_[T0[k], t_]; fs.append(warp(a_, b_[:, ax] - a_[:, ax], soft))
move = lambda q: q + np.c_[fs[0](q), fs[1](q), fs[2](q)]
N = move(V); left = np.abs(move(S0[ok]) - T0[ok]); print('after the warp the spots are off by: across %.4f, depth %.4f, height %.4f' % (left[:, 0].mean(), left[deep[ok], 1].mean(), left[:, 2].mean()))
E = []
for e in H['E']:  # eyeballs stay round: moved and sized as a whole
    q = np.array(e['V']); c = q.mean(0); r = .06; f = c + [0, r, 0]; m = move(np.array([f, f + [r, 0, 0], f - [r, 0, 0]])); sc = np.linalg.norm(m[1] - m[2]) / (2 * r); E.append(dict(V=((q - f) * sc + m[0]).round(5).tolist(), F=e['F'])); print('eye size x%.2f' % sc)
C['fitted'] = dict(V=N.round(5).tolist(), F=H['F'], E=E, face=H['face']); json.dump(C, open(W + 'cand.json', 'w'))

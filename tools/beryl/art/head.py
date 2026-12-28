# Her head, neck and shoulders after Muzzy's turnaround (work/headturn.png): onto_turn() moves Mikella's loops onto it,
# foot() makes the skin from the neck out under the collar, turn_paint() takes the colours from it. Called by body.py
import numpy as np

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ---- her head itself: Mikella's loops, moved onto Muzzy's turnaround (work/headturn.png), measured on its wireframe ----
# game units: across (0 = middle), forward, height. Mikella's are after scaling 1.15 with her chin at 6.30.
PROFILE = [((.284, 7.098), (.22, 7.19)), ((.367, 7.093), (.33, 7.14)), ((.074, 7.07), (0, 7.21)), ((-.025, 6.997), (-.18, 7.10)), ((-.064, 6.898), (-.29, 6.95)), ((-.078, 6.833), (-.32, 6.86)), ((-.234, 6.694), (-.29, 6.66)), ((-.117, 6.475), (-.23, 6.49)), ((-.097, 6.335), (-.24, 6.33)),
           ((.443, 6.95), (.434, 6.95)), ((.468, 6.85), (.440, 6.85)), ((.468, 6.754), (.432, 6.76)), ((.537, 6.593), (.508, 6.593)), ((.466, 6.554), (.445, 6.559)), ((.475, 6.494), (.463, 6.504)), ((.458, 6.467), (.440, 6.475)), ((.460, 6.431), (.449, 6.444)),
           ((.432, 6.401), (.409, 6.401)), ((.426, 6.359), (.418, 6.359)), ((.383, 6.300), (.384, 6.300)), ((.199, 6.315), (.205, 6.304)), ((.172, 6.26), (.146, 6.26))]  # middle line (forward, height)
FRONT = [((.133, 6.756), (.157, 6.756), .37), ((.071, 6.747), (.084, 6.747), .350), ((.203, 6.764), (.232, 6.763), .295), ((.133, 6.800), (.157, 6.782), .382), ((.133, 6.705), (.157, 6.727), .372), ((.062, 6.79), (.055, 6.80), None), ((.199, 6.852), (.222, 6.862), None),  # eye, brow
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
    e = np.linalg.norm(f(A) - B, axis=1); print('head: %d matching points, off by %.4f on average, %.4f at worst' % (n, e.mean(), e.max()))
    def g(q):  # the upper lip leads, the lower lip and the jaw stay behind it
        r = f(q); z, w = r[:, 2], ss(.10, .28, r[:, 1]); nose = 1 - ss(.015, .065, np.abs(r[:, 0])); hump = lambda m, s: np.exp(-((z - m) / s) ** 2)
        r[:, 1] += w * (-.006 * ss(6.474, 6.484, z) * ss(6.540, 6.510, z) - .012 * ss(6.480, 6.466, z) * ss(6.34, 6.41, z) + nose * (.021 * hump(6.650, .036) - .009 * hump(6.590, .016))); return r
    return g


# ---- her eyelids: their edge lies on the edge of the eye Muzzy's turnaround shows, and all of the lid lies in front of the eyeball. (across, height) ----
UPPER = [(.086, 6.737), (.095, 6.750), (.104, 6.7605), (.118, 6.7715), (.134, 6.7785), (.150, 6.7808), (.170, 6.7785), (.187, 6.7725), (.200, 6.7655), (.214, 6.7555), (.222, 6.7505)]
LOWER = [(.086, 6.737), (.097, 6.7345), (.119, 6.7318), (.135, 6.7292), (.150, 6.7285), (.174, 6.7318), (.195, 6.7400), (.213, 6.7468), (.222, 6.7505)]
LIDS = [((.095, 6.734), (.088, 6.7375)), ((.109, 6.752), (.104, 6.7605)), ((.136, 6.763), (.134, 6.7785)), ((.172, 6.769), (.170, 6.7785)), ((.213, 6.774), (.200, 6.7655)), ((.229, 6.772), (.214, 6.7555)), ((.238, 6.766), (.222, 6.7505)),
        ((.097, 6.727), (.097, 6.7345)), ((.119, 6.733), (.119, 6.7318)), ((.152, 6.733), (.150, 6.7285)), ((.175, 6.732), (.174, 6.7318)), ((.196, 6.737), (.195, 6.7400)), ((.224, 6.744), (.213, 6.7468))]
CLEAR = .012  # how far the lids stay in front of the eyeball
def bulge(x, z): d = np.abs(x) - .142; return .374 - np.where(d > 0, 10, 7) * d ** 2 - 9 * (z - 6.756) ** 2  # how far forward the eyeball reaches: round, its outer side turned back, as the side views show it
def ball(q): x = np.sign(q[..., :1]) * (.150 + (np.abs(q[..., :1]) - .150) * .93); z = q[..., 2:]; return np.concatenate([x, np.where(q[..., 1:2] > .24, np.maximum(bulge(x, z), .20), q[..., 1:2] - .008), z], -1)
def in_eye(P, grow=0):  # is a place inside the eye's outline, seen from the front?
    x, z = np.abs(P[..., 0]), P[..., 2]; u, l = np.array(UPPER), np.array(LOWER); return (x > u[0, 0] - grow) & (x < u[-1, 0] + grow) & (z < np.interp(x, *u.T) + grow) & (z > np.interp(x, *l.T) - grow)
def lids(U, ball):  # U: the head's points on the turnaround, ball: the eyeball's triangles there -> moves any point of the head so that the lids open as they should
    def front(x, z):  # how far forward the eyeball is there
        a, b, c = ball[:, 0], ball[:, 1], ball[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (b[:, 2] - a[:, 2]) * (c[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        s = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (z - a[:, 2]) * (c[:, 0] - a[:, 0])) / d; t = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (b[:, 2] - a[:, 2]) * (x - a[:, 0])) / d; k = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
        return (a[k, 1] + s[k] * (b[k, 1] - a[k, 1]) + t[k] * (c[k, 1] - a[k, 1])).max() if k.any() else -9
    U = U[(U[:, 0] > .03) & (U[:, 1] > .1)]; ring = lambda p: np.hypot((p[..., 0] - .155) / .115, (p[..., 2] - 6.756) / .060); A, B = [], []
    for (x, z), (x2, z2) in LIDS:
        d = np.hypot(U[:, 0] - x, U[:, 2] - z); near = np.where(d < d.min() + .0025)[0]; p = U[near[U[near, 1].argmax()]]; A.append(p); B.append([x2, max(float(bulge(x2, z2)), front(x2, z2)) + CLEAR, z2])
    off = lambda q: max(0, np.interp(q[0], *np.array(LOWER).T) - q[2], q[2] - np.interp(q[0], *np.array(UPPER).T), UPPER[0][0] - q[0], q[0] - UPPER[-1][0])  # how far outside the opening: the lids hug the ball, then rise to brow, nose and cheek
    e = ring(U); still = U[(e > 1) & (e < 2.2)]; A, B = np.r_[A, still], np.r_[B, still]; far = lambda a, A: np.linalg.norm(a[:, None] - A[None], axis=2)
    def solve(A, B): k = np.unique(np.round(A, 4), axis=0, return_index=True)[1]; A, B = A[k], B[k]; w = np.linalg.solve(far(A, A) - .00002 * np.eye(len(A)), B - A); return lambda r: r + far(r, A) @ w
    f1 = solve(A, B); zone = U[e < 1.5]; new = f1(zone); add = []  # then: every point of the lids' outside in front of the eyeball. the fold and the lining behind the edge go behind it
    for p, q in zip(zone, new):
        deep = ((np.hypot(zone[:, 0] - p[0], zone[:, 2] - p[2]) < .009) & (zone[:, 1] > p[1] + .008)).any() or in_eye(q, -.003)
        if deep and in_eye(q, .004) and not in_eye(q, -.013):  # the fold goes straight back from the edge
            u, l = np.interp(q[0], *np.array(UPPER).T), np.interp(q[0], *np.array(LOWER).T); q = np.array([q[0], q[1], u + .001 if u - q[2] < q[2] - l else l - .001])
        if deep and in_eye(q, .004) and not in_eye(q, -.013):  # the fold goes straight back from the edge
            u, l = np.interp(q[0], *np.array(UPPER).T), np.interp(q[0], *np.array(LOWER).T); q = np.array([q[0], q[1], u + .001 if u - q[2] < q[2] - l else l - .001])
        if deep and q[0] > .203: q = np.array([max(q[0], .2235), min(q[1], .285), q[2]])  # at the outer corner it goes out of sight sideways
        y = front(q[0], q[2]); add.append((p, [q[0], q[1] if y < 0 else min(q[1], y - .012) if deep else float(np.clip(q[1], y + CLEAR, y + CLEAR + 1.1 * off(q))), q[2]]))
    a, b = np.array([x for x, _ in add]), np.array([x for _, x in add]); f2 = solve(np.r_[a, A[ring(A) >= 1.5]], np.r_[b, B[ring(A) >= 1.5]])
    def f(q):
        q = np.atleast_2d(np.asarray(q, float)); s = np.where(q[:, :1] < 0, -1, 1) * [1, 0, 0] + [0, 1, 1]; r = q * s; return (r + (f2(r) - r) * ((1 - ss(1.5, 2.1, ring(r))) * ss(.1, .2, r[:, 1]))[:, None]) * s
    return f
def eye_paint(P, wob):  # the eyeball's colour, iris and pupil where the turnaround has them
    x, z = np.abs(P[:, 0]), P[:, 2]; r = np.hypot(x - .148, z - 6.756); a = np.arctan2(z - 6.756, x - .148); mix = lambda a, b, t: a + (b - a) * t[:, None]
    white = np.array([.69, .64, .60]) * (1 + .05 * (wob - .5))[:, None]; white = mix(white, np.array([.50, .28, .23]), np.maximum(1 - ss(.090, .101, x), ss(.198, .220, x) * .7))
    streak = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); iris = mix(np.array([.20, .30, .34]) * np.ones((len(x), 1)), np.array([.42, .55, .58]), ss(.028, .012, r) * .55 + .30 * streak * ss(.030, .020, r)); iris = mix(iris, np.array([.06, .10, .13]), ss(.0245, .0295, r)); iris = mix(iris, np.array([.02, .02, .025]), 1 - ss(.0115, .0140, r))
    out = mix(iris, white, ss(.0285, .0315, r)); u = np.interp(x, *np.array(UPPER).T); out = out * (.48 + .52 * ss(-.002, .018, u - z))[:, None]
    return mix(out, np.array([.85, .86, .86]), 1 - ss(.0035, .0060, np.hypot(P[:, 0] - np.sign(P[:, 0]) * .148 + .009, z - 6.767)))


# ---- her hairline: its height by angle round the head (0 = front, 90 = ear). Just under the goggles' strap, down along the temples ----
HAIRLINE = [(0, 7.040), (12, 7.036), (24, 7.012), (35, 6.975), (45, 6.935), (56, 6.895), (75, 6.925)]
def hairline(a): return np.interp(np.abs(a), *np.array(HAIRLINE).T)
class Skull:  # her head's own surface: how far out it is, seen from the middle (angle, height) or from the side (forward, height)
    def __init__(s, tris): s.t = np.concatenate([tris, tris[:, ::-1] * [-1, 1, 1]])
    def out(s, a, z, least=.3):
        d = np.array([np.sin(np.radians(a)), np.cos(np.radians(a))]); best = least; A, B, C = s.t[:, 0], s.t[:, 1], s.t[:, 2]
        for t in s.t[(s.t[..., 2].min(1) < z) & (s.t[..., 2].max(1) > z)]:
            p = [t[i, :2] + (t[(i + 1) % 3, :2] - t[i, :2]) * (z - t[i, 2]) / (t[(i + 1) % 3, 2] - t[i, 2]) for i in range(3) if (t[i, 2] - z) * (t[(i + 1) % 3, 2] - z) < 0]
            if len(p) < 2: continue
            m = np.array([d, -(p[1] - p[0])]).T
            if abs(np.linalg.det(m)) < 1e-9: continue
            r, k = np.linalg.solve(m, p[0] - [0, -.05])
            if -1e-6 <= k <= 1 + 1e-6 and r < .62: best = max(best, r)
        return best
    def at(s, a, z, off=0): r = s.out(a, z) + off; return np.array([r * np.sin(np.radians(a)), -.05 + r * np.cos(np.radians(a)), z])
    def side(s, y, z):
        a, b, c = s.t[:, 0, 1:], s.t[:, 1, 1:], s.t[:, 2, 1:]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        u = ((y - a[:, 0]) * (c[:, 1] - a[:, 1]) - (z - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (z - a[:, 1]) - (b[:, 1] - a[:, 1]) * (y - a[:, 0])) / d; k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        return (s.t[k, 0, 0] + u[k] * (s.t[k, 1, 0] - s.t[k, 0, 0]) + v[k] * (s.t[k, 2, 0] - s.t[k, 0, 0])).max() if k.any() else 0

# her hair as one smooth body, read off the outlines of his turnaround with hair (side and back view): height -> back edge, front edge, half width
HAIR_BACK = [(6.50, -.22), (6.545, -.271), (6.636, -.317), (6.715, -.330), (6.806, -.335), (6.931, -.355), (7.03, -.345), (7.13, -.31), (7.204, -.249), (7.25, -.158), (7.284, -.044), (7.295, .02)]
HAIR_FRONT = [(6.50, .30), (7.0, .385), (7.04, .375), (7.10, .335), (7.17, .275), (7.216, .262), (7.266, .190), (7.289, .09), (7.295, .02)]
HAIR_HALF = [(6.50, .22), (6.545, .24), (6.624, .296), (6.76, .337), (6.897, .346), (7.011, .322), (7.125, .275), (7.216, .205), (7.273, .137), (7.295, .02)]
def in_hair(P):
    P = np.asarray(P, float); z = P[..., 2]; b, f, w = (np.interp(z, *np.array(t).T) for t in (HAIR_BACK, HAIR_FRONT, HAIR_HALF)); return (np.abs(P[..., 0] / w) ** 2.2 + np.abs((P[..., 1] - (b + f) / 2) / ((f - b) / 2 + 1e-6)) ** 2.2 < 1) & (z < 7.295) & (z > 6.45)
def hair_edge(o, d):  # from a point inside along a direction to the outside of her hair
    t = np.linspace(.02, .75, 740); k = in_hair(np.asarray(o) + t[:, None] * d); return t[np.where(k)[0].max()] if k.any() else .02
HAIR_NAPE = [(75, 6.925), (90, 6.88), (105, 6.74), (118, 6.63), (135, 6.565), (155, 6.535), (180, 6.52)]
BRAID_Y = [(4.2, -.90), (5.9, -.90), (6.1, -.88), (6.30, -.83), (6.55, -.73), (6.75, -.66), (6.87, -.62), (7.0, -.60), (7.3, -.50)]
def hair_paint(work, views, P, N):  # colour and trust from the eight views of the turnaround with hair
    sharp = views.enlarged(work + '/hairturn.png', (0, 0, 1344, 756)); P = P.copy(); low = P[:, 2] < 5.90; z2 = np.where(low, 5.90 + np.mod(P[:, 2] - 5.90, .224), P[:, 2]); by = lambda z: np.interp(z, *np.array(BRAID_Y).T); P[:, 1] += np.where(low, by(z2) - by(P[:, 2]), 0); P[:, 2] = z2  # the picture ends at her shoulders: further down the plait repeats
    tail = P[:, 1] < -.40; num = np.zeros((len(P), 3)); den = np.zeros(len(P))
    for cx, th in ((87.8, 0), (251.5, .5), (428.3, np.pi / 2), (588, 2.642), (756, np.pi), (924, -2.642), (1083, -np.pi / 2), (1258, -.5)):
        c, s = np.cos(th), np.sin(th); u = -P[:, 0] * c - P[:, 1] * s; b = views.look_up(sharp, (cx + u * K) * 3, (CHIN_ROW - (P[:, 2] - 6.30) * K) * 3); face = N @ np.array([-s, c, 0])
        red = ss(.18, .28, b[:, 0] - b[:, 2]) * (1 - ss(.50, .58, b[:, 1] / (b[:, 0] + .01))); w = np.clip((face - .10) / .90, 0, 1) ** 9 * red * np.where(tail & (np.abs(th) < 2), 0, 1); num += b * w[:, None]; den += w
    b = views.look_up(sharp, (756 + np.clip(P[:, 0], -.12, .12) * .85 * K) * 3, (CHIN_ROW - (np.minimum(P[:, 2], 7.20) - 6.30) * K) * 3); num += b * (.004 * tail)[:, None]; den += .004 * tail  # what no view shows of the tail borrows the middle of its back
    return num / np.maximum(den, 1e-5)[:, None], np.clip(den / .003, 0, 1)


FOUND = {}  # the three-quarter views' middle and angle, found on the face, used again for the neck
def turn_paint(work, views, P, N):
    # colour and trust of each place of her head from the turnaround: front, both three-quarter views, both sides. The angles in between are found by comparing with the front
    sharp = views.enlarged(work + '/headturn.png', (0, 0, 1344, 756)); row = lambda z, dz=0: (CHIN_ROW + dz - (z - 6.30) * K) * 3
    def look(cx, th, dz=0):  # th: how far she is turned; + shows her left side
        c, s = np.cos(th), np.sin(th); u = -P[:, 0] * c - P[:, 1] * s; face = N @ np.array([-s, c, 0]); return views.look_up(sharp, (cx + u * K) * 3, row(P[:, 2], dz)), face
    lid = in_eye(P, .03) & (P[:, 1] > .2)  # round the eyes only the front view counts: from the side the eye would land on the lids
    num = np.zeros((len(P), 3)); den = np.zeros(len(P)); a, fa = look(87.5, 0); w = np.clip((fa - .15) / .85, 0, 1) ** 3 * 1.6; num += a * w[:, None]; den += w; pick = np.random.default_rng(2).permutation(np.where((fa > .55) & (P[:, 2] > 6.36) & (P[:, 2] < 7.0))[0])[:4000]; P0, N0 = P, N
    for cx0, th0, wide in ((251.5, .50, .16), (1258, -.50, .16), (428.3, np.pi / 2, .02), (1083, -np.pi / 2, .02)):
        P, N = P0[pick], N0[pick]; best = (9,)
        if cx0 in FOUND: cx, th = FOUND[cx0]
        elif wide > .1:
            for step in (1, .33):
                cs, ts = (best[1], best[2]) if len(best) > 1 else (cx0, th0)
                for cx in cs + np.arange(-5, 6) * 2 * step:
                    for th in ts + np.arange(-3, 4) * wide / 3 * step:
                        b, fb = look(cx, th); g = fb > .5
                        if g.sum() > 300: e = np.abs((b[g] - b[g].mean(0)) - (a[pick][g] - a[pick][g].mean(0))).mean(); best = min(best, (e, cx, th))
            cx, th = FOUND[cx0] = best[1:]
        else: cx, th = cx0, th0
        P, N = P0, N0; b, fb = look(cx, th); w = np.where(lid & (fa > .25), 0, np.clip((fb - .30) / .70, 0, 1) ** 3); num += b * w[:, None]; den += w; print('  view at px %.0f, turned %.0f degrees' % (cx, np.degrees(th)), 'difference %.3f' % best[0] if len(best) > 1 else '')
    out = np.clip(num / np.maximum(den, 1e-5)[:, None], 0, 1); edge = in_eye(P, .0015) & (P[:, 1] > .2); up = P[:, 2] > np.interp(np.abs(P[:, 0]), [.086, .222], [6.742, 6.755]); out[edge] = np.where(up[edge, None], [.17, .085, .06], [.36, .19, .14]); den[edge] = 1  # the lids' own thickness: lash line above, bare rim below
    grey = ss(.20, .30, (out[:, 0] - out[:, 2]) / (out[:, 0] + .01)); return out, np.clip(den / .05, 0, 1) * np.where(P0[:, 2] < 6.30, grey, 1)  # below the chin: the grey behind the bust is not skin


# the skin from the neck to under the collar: five rays (0 = front, 90 = side, 180 = back), each from the neck outwards: across, forward, height
RAYS = {0: [(0, .160, 6.09), (0, .185, 5.995), (0, .235, 5.915), (0, .27, 5.84)], 45: [(.185, .105, 6.13), (.27, .14, 6.035), (.40, .19, 5.975), (.54, .20, 5.90)],
        90: [(.272, -.06, 6.250), (.345, -.075, 6.205), (.460, -.09, 6.155), (.60, -.10, 6.09)], 135: [(.212, -.225, 6.285), (.290, -.30, 6.230), (.41, -.375, 6.17), (.55, -.45, 6.07)], 180: [(0, -.245, 6.28), (0, -.29, 6.18), (0, -.36, 6.10), (0, -.48, 6.02)]}
def seam(a): return np.interp(np.abs(a), [0, 60, 120, 180], [6.215, 6.29, 6.34, 6.38])  # the height where the head's own skin ends, by angle around the neck
def strong_neck(P):  # the bought head's neck is a slim woman's: thicker here, the jaw stays as it is
    k = (ss(6.52, 6.34, P[:, 2]) * (1 - ss(.02, .16, P[:, 1]) * ss(6.27, 6.33, P[:, 2])))[:, None]; mid = np.array([0, -.05, 0]); return P + (P - mid) * [.17, .10, 0] * k
def foot(tris, chest, cols=24):
    # tris: the head's triangles where they end up. -> rows of points around the neck, the first two lying on it
    mid = np.array([0, -.05])
    def on_neck(z, a):  # where a ray from inside the neck leaves it at that height
        d = np.array([np.sin(a), np.cos(a)]); best = 0
        for t in tris[(tris[..., 2].min(1) < z) & (tris[..., 2].max(1) > z)]:
            p = [t[i, :2] + (t[(i + 1) % 3, :2] - t[i, :2]) * (z - t[i, 2]) / (t[(i + 1) % 3, 2] - t[i, 2]) for i in range(3) if (t[i, 2] - z) * (t[(i + 1) % 3, 2] - z) < 0]
            if len(p) < 2: continue
            e = p[1] - p[0]; m = np.array([d, -e]).T
            if abs(np.linalg.det(m)) < 1e-9: continue
            r, k = np.linalg.solve(m, p[0] - mid)
            if -1e-6 <= k <= 1 + 1e-6 and .08 < r < .36: best = max(best, r)
        return best or .21
    keys = sorted(RAYS); full = [(-k, [(-x, y, z) for x, y, z in RAYS[k]]) for k in keys[::-1][:-1]] + [(k, RAYS[k]) for k in keys]; full = [(k - 360, v) for k, v in full if k > 0] + full + [(k + 360, v) for k, v in full if k < 0]; full = sorted({k: v for k, v in full}.items()); A = np.array([k for k, _ in full], float); V = np.array([v for _, v in full], float)
    rows = [[] for _ in range(6)]
    for c in range(cols):
        a = c * 360 / cols; a = a - 360 if a > 180 else a; i = np.clip(np.searchsorted(A, a, 'right') - 1, 1, len(A) - 3); f = (a - A[i]) / (A[i + 1] - A[i]); g = V[i - 1:i + 3]
        ray = .5 * (2 * g[1] + (g[2] - g[0]) * f + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * f ** 2 + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * f ** 3); z0 = float(seam(a)); q = np.radians(a)
        for k, (z, d) in enumerate(((z0 + .004, -.003), (z0 - .03, .006))): r = on_neck(z, q) + d; rows[k].append([r * np.sin(q), mid[1] + r * np.cos(q), z])
        for k, p in enumerate(ray):
            if p[1] > .06 and k >= 1:
                y = chest(float(np.clip(p[0], -.58, .58)), min(p[2], 5.93))
                if y is not None: p = np.array([p[0], p[1] + (y + .006 - p[1]) * (0, .45, 1, 1)[k] * float(ss(.04, .16, p[1])), p[2]])
            rows[k + 2].append(p)
    return np.array(rows)

# Paints a model from pictures of it.
# Step 1 (mayapy views.py <work folder> <target>): lines my flat turns (work/turns/<view>.png, 256 px a unit, middle height 3.8)
#   up with the four views of the target picture, first as a whole, then patch by patch -> work/turns/fit.npz
# Step 2 (paint(), called by body.py): every spot of the texture takes its colour from the views that see it best.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *
from PySide6.QtGui import QImage

K = 89.0      # target pixels a unit
GROUND = 722  # the target's row where the soles stand
TOP, ROWS = 24, 712
VIEWS = dict(front=(180, 215, 215), left=(270, 545, 118), back=(0, 856, 205), right=(90, 1172, 118))  # angle, middle on the target, half the width used


def picture(path):
    q = QImage(path).convertToFormat(QImage.Format_RGB888)
    return np.frombuffer(q.constBits(), np.uint8).reshape(q.height(), q.bytesPerLine())[:, :q.width() * 3].reshape(q.height(), q.width(), 3) / 255.0


BIG = 3
def enlarged(path, box):
    # a part of a picture, three times as large, its soft edges pulled crisp (each spot moves toward the lighter or darker side it belongs to). box: x0, y0, x1, y1
    keep = '%s.big-%d-%d-%d-%d.npy' % ((path,) + tuple(box))
    if os.path.exists(keep) and os.path.getmtime(keep) > os.path.getmtime(path): return np.load(keep).astype(np.float32) / 255
    a = picture(path)[box[1]:box[3], box[0]:box[2]].astype(np.float32)
    for ax in (0, 1):  # a smooth curve through the pixels
        n = a.shape[ax]; t = np.arange(n * BIG) / BIG; i = t.astype(int); f = (t - i).astype(np.float32).reshape([-1, 1, 1] if ax == 0 else [1, -1, 1]); g = [np.take(a, np.clip(i + d, 0, n - 1), ax) for d in (-1, 0, 1, 2)]
        a = g[1] + .5 * f * (g[2] - g[0] + f * (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3] + f * (3 * (g[1] - g[2]) + g[3] - g[0])))
    soft = a.copy()
    for _ in range(7):
        l = a.mean(2); up = (blur(blur(l, 3), 5) - blur(l, 3) < 0)[..., None]; hi, lo = a.copy(), a.copy()
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(a, d, ax); np.maximum(hi, r, hi); np.minimum(lo, r, lo)
        a = a + .30 * (np.where(up, hi, lo) - a)
    a = np.clip(.75 * a + .25 * soft, 0, 1); np.save(keep, (a * 255 + .5).astype(np.uint8)); return a.astype(np.float32)


def look_up(img, x, y):
    h, w = img.shape[:2]; sh = np.shape(x)
    x = np.clip(np.ravel(x), 0, w - 1.001); y = np.clip(np.ravel(y), 0, h - 1.001)
    i, j = x.astype(int), y.astype(int); a, b = x - i, y - j
    if img.ndim == 3: a, b = a[:, None], b[:, None]
    out = (img[j, i] * (1 - a) + img[j, i + 1] * a) * (1 - b) + (img[j + 1, i] * (1 - a) + img[j + 1, i + 1] * a) * b
    return out.reshape(sh + img.shape[2:])


def eye_of(name):
    a = np.radians(VIEWS[name][0]); return np.array([np.sin(a), -np.cos(a), 0])


def flat(name, P):
    # where a place lies in a view, in units: right, up, and how near it is to the eye
    a = np.radians(VIEWS[name][0]); return P @ np.array([np.cos(a), np.sin(a), 0]), P[..., 2], P @ eye_of(name)


def fit(work, target):
    T = picture(target); out = {}; t0 = time.time(); GY = GROUND - TOP
    for name, (ang, mid, half) in VIEWS.items():
        M = picture('%s/turns/%s.png' % (work, name)); H, W = ROWS, 2 * half
        soft = np.stack([blur(M[..., c], 3) for c in range(3)], 2); bg = M[4, 4]; Tb = T[TOP:TOP + H, mid - half:mid + half]
        gy, gx = np.mgrid[0:H, 0:W] * 1.0

        def mine(s, dx, dy, n=1):  # my turn as it would lie on the target's pixels
            ux = (gx[::n, ::n] - half - dx) / (K * s); uz = (GY - dy - gy[::n, ::n]) / (K * s)
            return look_up(soft, 768 + ux * 256, 1024 - (uz - 3.8) * 256)

        Ts = Tb[::4, ::4]; dark = np.abs(Ts - .13).sum(2); best = (9, 1.0, 0.0, 0.0)
        for st in (8, 4, 2, 1, .5):
            def score(q):
                m = mine(*q, 4); on = np.abs(m - bg).sum(2) > .06
                return (np.abs(m - Ts).sum(2)[on].mean() - .25 * dark[on].mean(),) + q
            tries = [(best[1] + ds * st * .003, best[2] + ex * st, best[3] + ey * st) for ds in (-1, 0, 1) for ex in (-2, -1, 0, 1, 2) for ey in (-2, -1, 0, 1, 2)]
            best = min(WORK.map(score, tries))
        _, s, dx, dy = best; m = mine(s, dx, dy); on = (np.abs(m - bg).sum(2) > .06) * 1.0; fx = np.zeros((H, W)); fy = fx.copy()

        def norm(a, w): mu = blur(a, w); return (a - mu) / np.sqrt(blur((a - mu) ** 2, w) + .004)
        def feat(I): return np.stack([norm(I.mean(2), 31), norm(I[..., 0] - I[..., 2], 31) * .7, (I[..., 1] - I[..., 0]) * 3], 2)
        A, B = feat(m), feat(Tb)
        for win, reach, step, sm in ((45, 12, 3, 41), (25, 5, 1, 25), (13, 2, 1, 15)):
            n = reach // step; D = [(a * step, b * step) for a in range(-n, n + 1) for b in range(-n, n + 1)]; base = blur(on, win) + .05

            def cost(d):
                sB = look_up(B, gx + fx + d[0], gy + fy + d[1])
                return blur(np.abs(sB - A).sum(2) * on, win) / base + .012 * np.hypot(*d)
            C = np.stack(list(WORK.map(cost, D))); i = C.argmin(0); Da = np.array(D, float)
            gain = np.clip(np.median(C, 0) - C.min(0), .001, 9) * on; ww = blur(gain, sm) + 1e-6
            fx = fx + blur(Da[i, 0] * gain, sm) / ww; fy = fy + blur(Da[i, 1] * gain, sm) / ww
        W2 = look_up(Tb, gx + fx, gy + fy); k = on > .5
        print(name, 'scale %.3f shift %.1f %.1f, patches move %.1f px on average, difference %.3f -> %.3f, %.0f s' % (s, dx, dy, np.hypot(fx, fy)[k].mean(), np.abs(m - Tb).mean(2)[k].mean(), np.abs(m - W2).mean(2)[k].mean(), time.time() - t0), flush=True)
        out[name] = np.array([s, dx, dy]); out[name + '_f'] = np.stack([fx, fy], 2).astype(np.float32)
    np.savez(work + '/turns/fit.npz', **out)


def depth(name, tris, q=150):
    # how near the nearest surface is, for every spot of a view
    X, Z, N = (a.reshape(-1, 3) for a in flat(name, tris.reshape(-1, 3))); W, H = 6 * q, 8 * q
    buf = np.full((H, W), -99.0); x, y = (X + 3) * q, (7.8 - Z) * q
    for a, b, n in zip(x, y, N):
        x0, x1, y0, y1 = int(max(a.min(), 0)), int(min(a.max() + 2, W)), int(max(b.min(), 0)), int(min(b.max() + 2, H))
        d = (a[1] - a[0]) * (b[2] - b[0]) - (b[1] - b[0]) * (a[2] - a[0])
        if abs(d) < 1e-6 or x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .0, np.arange(y0, y1) + .0)
        u = ((gx - a[0]) * (b[2] - b[0]) - (gy - b[0]) * (a[2] - a[0])) / d; v = ((a[1] - a[0]) * (gy - b[0]) - (b[1] - b[0]) * (gx - a[0])) / d
        k = (u > -.02) & (v > -.02) & (u + v < 1.02); z = n[0] + u * (n[1] - n[0]) + v * (n[2] - n[0])
        s = buf[y0:y1, x0:x1]; s[k] = np.maximum(s[k], z[k])
    return buf


def paint(P, N, work, target, tris, mirror=None):
    # colour and trust per place. mirror: which places also stand for their mirrored twin
    T = picture(target); F = np.load(work + '/turns/fit.npz'); sharp = enlarged(target, (0, 0, T.shape[1], TOP + ROWS + 8))
    near = dict(zip(VIEWS, WORK.map(lambda n: depth(n, tris), VIEWS))); num = np.zeros((len(P), 3)); den = np.zeros(len(P))

    def one(name, p, n):
        s, dx, dy = F[name]; f = F[name + '_f']; mid, half = VIEWS[name][1:]; x, z, d = flat(name, p); face = n @ eye_of(name); B = near[name]
        i, j = ((x + 3) * 150).astype(int), ((7.8 - z) * 150).astype(int); ok = np.ones(len(p)); rim = np.ones(len(p))
        for ox, oy in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3)):
            b = B[np.clip(j + oy, 0, B.shape[0] - 1), np.clip(i + ox, 0, B.shape[1] - 1)]
            ok *= (b < d + .035 + .05 * (1 - np.clip(face, 0, 1))) * 1.0 if ox == oy == 0 else np.where(b > d + .12, .25, 1)
            rim *= np.where(b < -50, .05, 1)  # the outline: the dark background would bleed in
        u, v = x * K * s + half + dx, GROUND - TOP - dy - z * K * s; g = look_up(f, u, v)
        col = look_up(sharp, (mid - half + u + g[:, 0]) * BIG, (TOP + v + g[:, 1]) * BIG); inside = (u > 2) & (u < 2 * half - 3) & (v > 0) & (v < ROWS - 1)
        return np.clip(col, 0, 1), np.clip((face - .12) / .88, 0, 1) ** 4 * ok * rim * inside

    for name in VIEWS: c_, w = one(name, P, N); num += c_ * w[:, None]; den += w
    if mirror is not None:
        need = mirror * np.clip(1 - den / .06, 0, 1); m = np.array([-1, 1, 1])
        for name in VIEWS: c_, w = one(name, P * m, N * m); w = w * need; num += c_ * w[:, None]; den += w
    return num / np.maximum(den, 1e-6)[:, None], np.clip(den / .04, 0, 1)


def closeup(P, N, work, tris, k=220.0, mid=(644.45, 847.2), zmid=6.6, box=(452, 660, 838, 1104)):
    # the head from the front on the earlier sheet (work/cleaned.png), lined up with fit.py: colour and trust per place
    sharp = enlarged(work + '/cleaned.png', (440, 630, 850, 1116)); B = depth('front', tris)
    x, z, d = flat('front', P); face = N @ eye_of('front'); i, j = ((x + 3) * 150).astype(int), ((7.8 - z) * 150).astype(int); seen = B[np.clip(j, 0, B.shape[0] - 1), np.clip(i, 0, B.shape[1] - 1)] < d + .06
    u, v = mid[0] + x * k, mid[1] - (z - zmid) * k; edge = np.minimum(np.minimum(u - box[0], box[2] - u), np.minimum(v - box[1], box[3] - v))
    return np.clip(look_up(sharp, (u - 440) * BIG, (v - 630) * BIG), 0, 1), np.clip((face - .30) / .30, 0, 1) * seen * np.clip(edge / 14, 0, 1)


if __name__ == '__main__': fit(sys.argv[1], sys.argv[2])

# Model, unwrap and paint in code. Z is up, sizes are the game's. Run with Maya's Python (it has numpy).
# A face is a flat convex polygon: 3-D points, normals, its flat shape on the texture (same units) and which of its
# edges are sharp. Faces that share a chart lie side by side on the texture. paint.py-style functions get every
# texel's place, normal, distance to the nearest sharp edge and shade (how open to the sky it is).
import numpy as np, zlib, struct, json, os
from concurrent.futures import ThreadPoolExecutor
WORK = ThreadPoolExecutor(max(2, min(8, (os.cpu_count() or 4) // 2)))  # half the computer's cores at most

def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.maximum(n, 1e-9)

def rot(axis, deg):
    a = unit(axis); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K

class Mesh:
    def __init__(s): s.faces, s.charts = [], 0
    def chart(s): s.charts += 1; return s.charts - 1
    def face(s, pts, mat, normals=None, uv=None, hard=None, chart=None, seed=None, bone=0):
        pts = np.asarray(pts, float)
        n = np.zeros(3)
        for i in range(len(pts)): n += np.cross(pts[i], pts[(i + 1) % len(pts)])
        n = unit(n)
        if uv is None:  # flat: its own plane, up stays up on the texture
            up = np.array([0, 0, 1.0]) if abs(n[2]) < .95 else np.array([0, 1.0, 0])
            x = unit(np.cross(up, n)); y = np.cross(n, x); uv = np.stack([pts @ x, pts @ y], 1)
        s.faces.append(dict(p=pts, n=np.tile(n, (len(pts), 1)) if normals is None else np.asarray(normals, float), uv=np.asarray(uv, float),
            hard=[True] * len(pts) if hard is None else hard, mat=mat, chart=s.chart() if chart is None else chart,
            seed=len(s.faces) if seed is None else seed, bone=bone))
    def add(s, o, R=np.eye(3), t=(0, 0, 0), share=None):
        # share: a dict; copies added with the same one lie on the same texture (mirrors and repeats cost nothing)
        m = {} if share is None else share
        for f in o.faces:
            c = m.setdefault(f['chart'], None)
            if c is None: c = m[f['chart']] = s.chart()
            s.faces.append(dict(f, p=f['p'] @ R.T + np.asarray(t, float), n=f['n'] @ R.T, chart=c, copy=f.get('copy', False) or bool(share is not None and m.get('used'))))
        if share is not None and type(share) is dict: m['used'] = True
    def tris(s): return sum(len(f['p']) - 2 for f in s.faces)

def box(size, mat, taper=(1, 1), bevel=0.0):
    # a box standing on z = 0; taper: how wide its top is; bevel: cut long edges
    m = Mesh(); x, y, z = np.asarray(size, float) / [2, 2, 1]
    b = bevel
    o = [(-x, -y), (x, -y), (x, y), (-x, y)] if b == 0 else [(-x + b, -y), (x - b, -y), (x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b)]
    lo = [np.array([a, c, 0]) for a, c in o]; hi = [np.array([a * taper[0], c * taper[1], z]) for a, c in o]; k = len(o)
    for i in range(k): m.face([lo[i], lo[(i + 1) % k], hi[(i + 1) % k], hi[i]], mat)
    m.face(hi, mat); m.face(lo[::-1], mat)
    return m

def lathe(profile, sides, mat, mats=None, smooth=True, start=0.0):
    # profile: (radius, z) from bottom to top, seen from outside; one chart per step, unrolled
    m = Mesh(); a = np.linspace(0, 2 * np.pi, sides + 1) + start
    for j in range(len(profile) - 1):
        (r0, z0), (r1, z1) = profile[j], profile[j + 1]
        L = np.hypot(r1 - r0, z1 - z0); R = max(r0, r1); c = m.chart(); mt = mats[j] if mats else mat
        nr, nz = (z1 - z0) / max(L, 1e-9), (r0 - r1) / max(L, 1e-9)
        for i in range(sides):
            p, n, u = [], [], []
            for (k, r, z, v) in ((i, r0, z0, 0), (i + 1, r0, z0, 0), (i + 1, r1, z1, L), (i, r1, z1, L)):
                if r < 1e-6 and p and v == L and any(np.allclose(q, [0, 0, z]) for q in p): continue
                if r < 1e-6 and v == 0 and k == i + 1: continue
                p.append([r * np.cos(a[k]), r * np.sin(a[k]), z]); n.append([nr * np.cos(a[k]), nr * np.sin(a[k]), nz])
                u.append([r * np.cos(a[k]), r * np.sin(a[k])] if abs(nz) > .8 else [a[k] * R, v])  # a flat ring lies flat
            f = len(p) == 4
            m.face(p, mt, n if smooth else None, u, [True, False, True, False] if f else ([True, False, False] if r1 < 1e-6 else [False, True, False]), c, seed=j)
    return m

def tube(path, r, sides, mat):
    m = Mesh(); path = np.asarray(path, float); T = unit(np.gradient(path, axis=0)); x = unit(np.cross(T[0], [.3, .2, 1])); rings = []
    for t in T: x = unit(x - t * (x @ t)); rings.append((x, np.cross(t, x)))
    a = np.linspace(0, 2 * np.pi, sides + 1); c = m.chart(); v = 0; rr = np.broadcast_to(r, len(path))
    for j in range(len(path) - 1):
        L = np.linalg.norm(path[j + 1] - path[j])
        for i in range(sides):
            p, n, u = [], [], []
            for jj, ii, vv in ((j, i, v), (j, i + 1, v), (j + 1, i + 1, v + L), (j + 1, i, v + L)):
                d = np.cos(a[ii]) * rings[jj][0] + np.sin(a[ii]) * rings[jj][1]; p.append(path[jj] + d * rr[jj]); n.append(d); u.append([a[ii] * rr.max(), vv])
            m.face(p, mat, n, u, [False] * 4, c, seed=0)
        v += L
    return m

def polytope(planes, mat, size=50):
    # what is left inside all planes (normal, distance): crystal facets
    m = Mesh(); P = [(unit(n), d) for n, d in planes]
    for i, (n, d) in enumerate(P):
        x = unit(np.cross(n, [.31, .17, .93])); y = np.cross(n, x); poly = [n * d + size * (x * a + y * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k, (q, e) in enumerate(P):
            if k == i or not poly: continue
            out, s = [], [e - p @ q for p in poly]
            for j in range(len(poly)):
                a, b, sa, sb = poly[j], poly[(j + 1) % len(poly)], s[j], s[(j + 1) % len(poly)]
                if sa >= 0: out.append(a)
                if (sa >= 0) != (sb >= 0): out.append(a + (b - a) * sa / (sa - sb))
            poly = out
        keep = [p for j, p in enumerate(poly) if np.linalg.norm(p - poly[j - 1]) > 1e-3] if poly else []
        if len(keep) >= 3: m.face(keep, mat, seed=i)
    return m

# ---- the texture ----
def pack(m, size, pad=5, weight=None):
    # every chart as a rectangle, on shelves, as big as fits; weight: a material's share of detail
    ch = {}
    for f in m.faces:
        if not f.get('copy'): ch.setdefault(f['chart'], []).append(f)
    B = {}
    for c, fs in ch.items():
        w = (weight or {}).get(fs[0]['mat'], 1.0); q = np.concatenate([f['uv'] for f in fs]) * w; lo, hi = q.min(0), q.max(0); B[c] = (lo, hi - lo, w)
    order = sorted(B, key=lambda c: -B[c][1][1])
    def fit(k):
        x = y = pad; h = 0; at = {}
        for c in order:
            w, hh = B[c][1] * k + 2 * pad
            if w > size: return None
            if x + w > size: x, y, h = pad, y + h, 0
            if y + hh > size: return None
            at[c] = (x + pad / 2, y + pad / 2); x += w; h = max(h, hh)
        return at
    a, b = 1.0, 2000.0
    for _ in range(40):
        k = (a + b) / 2
        if fit(k): a = k
        else: b = k
    at = fit(a)
    for f in m.faces:
        lo, _, w = B[f['chart']]; f['px'] = (f['uv'] * w - lo) * a + at[f['chart']]; f['k'] = a * w
    return a

def noise(p, scale, seed=0):
    p = np.asarray(p) * scale + seed * 17.31; i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); q = i + o
        h = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + seed * 144269) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) & 0xffff) / 65535.0
        out = out + h * np.prod(np.where(o, f, 1 - f), -1)
    return out
def fbm(p, scale, seed=0, n=4): return sum(a * .5 ** i for i, a in enumerate(WORK.map(lambda i: noise(p, scale * 2 ** i, seed + i), range(n)))) / sum(.5 ** i for i in range(n))
def cells(p, scale, seed=0):
    # nearest and second nearest point of a jittered grid, and the cell's own random number
    p = np.asarray(p) * scale; i = np.floor(p).astype(np.int64); d1 = np.full(p.shape[:-1], 9.0); d2 = d1.copy(); idv = np.zeros(p.shape[:-1])
    for c in range(27):
        q = i + np.array([c % 3 - 1, c // 3 % 3 - 1, c // 9 - 1]); r = [((q[..., 0] * 73856093 ^ q[..., 1] * 19349663 ^ q[..., 2] * 83492791 ^ (seed * 7919 + k * 104729)) * 2654435761 & 0xffffffff) / 4294967296.0 for k in range(4)]
        d = np.linalg.norm(q + np.stack(r[:3], -1) - p, axis=-1); n = d < d1
        d2 = np.where(n, d1, np.minimum(d2, d)); idv = np.where(n, r[3], idv); d1 = np.where(n, d, d1)
    return d1, d2, idv

def raster(m, size):
    # per texel: place, normal, distance to a sharp edge, material, the face's seed
    P = np.zeros((size, size, 3)); N = np.zeros((size, size, 3)); E = np.full((size, size), 9.0); M = np.full((size, size), -1); S = np.zeros((size, size), int)
    C = np.zeros((size, size, 2)); mats = sorted({f['mat'] for f in m.faces}); D = np.full((size, size), 9.0); X_ = np.zeros((size, size, 3))
    for f in m.faces:
        if f.get('copy'): continue
        q = f['px']; k = len(q); lo = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); hi = np.minimum(np.ceil(q.max(0)).astype(int) + 3, size)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); g = np.stack([X, Y], -1)
        out = np.zeros(X.shape); e = np.full(X.shape, 9.0); area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); sg = np.sign(area) or 1
        for i in range(k):
            a, b = q[i], q[(i + 1) % k]; L = np.linalg.norm(b - a)
            if L < 1e-6: continue
            d = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / L * sg; out = np.maximum(out, -d)
            if f['hard'][i]: e = np.minimum(e, np.maximum(d, 0) / f['k'])
        s = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; w = (out <= 1.6) & (out < D[s])
        if not w.any(): continue
        # place: a flat map from texture to 3-D (least squares), normals blended the same way
        A = np.c_[q, np.ones(k)]; G = np.concatenate([g, np.ones(X.shape + (1,))], -1)
        P[s][w] = (G @ np.linalg.lstsq(A, f['p'], rcond=None)[0])[w]; N[s][w] = unit(G @ np.linalg.lstsq(A, f['n'], rcond=None)[0])[w]
        if f.get('src') is not None: X_[s][w] = (G @ np.linalg.lstsq(A, f['src'], rcond=None)[0])[w]  # a place on a picture, and how strongly it shows
        else: X_[s][w] = 0
        E[s] = np.where(w, e, E[s]); M[s] = np.where(w, mats.index(f['mat']), M[s]); S[s] = np.where(w, f['seed'], S[s]); D[s] = np.where(w, out, D[s])
        C[s][w] = (g[w] - q.min(0)) / np.maximum(q.max(0) - q.min(0), 1)
    return dict(P=P, N=N, E=E, M=M, S=S, C=C, X=X_, mats=mats, on=M >= 0, size=size)

def shade(m, r, step=5, rays=48, far=3.0, ground=None, seed=1):
    # how open each place is to the sky, from rays against the mesh, at every step-th texel, then spread out
    T = np.array([[f['p'][0], f['p'][i], f['p'][i + 1]] for f in m.faces for i in range(1, len(f['p']) - 1)]).astype(np.float32); a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    rg = np.random.default_rng(seed); d = unit(rg.normal(size=(rays, 3))).astype(np.float32); ys, xs = np.nonzero(r['on'][::step, ::step]); ys, xs = ys * step, xs * step
    P, N = r['P'][ys, xs].astype(np.float32), r['N'][ys, xs].astype(np.float32); o = P + N * .03; tot = np.zeros(len(P)); w = np.zeros(len(P))
    def one(dd):
        c = N @ dd; use = c > .05
        O = o[use]; h = np.cross(dd, e2); det = np.einsum('ij,ij->i', e1, h); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); hit = np.zeros(len(O), bool)
        for i in range(0, len(O), 1500):
            s = O[i:i + 1500, None] - a[None]; u = np.einsum('ijk,jk->ij', s, h) * inv; q = np.cross(s, e1[None]); v = (q @ dd) * inv; t = np.einsum('ijk,jk->ij', q, e2) * inv
            hit[i:i + 1500] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01) & (t < far) & ok).any(1)
        if ground is not None and dd[2] < 0: hit |= (O[:, 2] - ground) / -dd[2] < far * .6
        return use, c[use], hit
    for use, c, hit in WORK.map(one, d): tot[use] += c * ~hit; w[use] += c
    v = np.where(w > 0, tot / np.maximum(w, 1e-6), 1); size = r['size']; num = np.zeros((size, size)); den = num.copy(); num[ys, xs] = v; den[ys, xs] = 1
    out = np.zeros((size, size)); left = r['on'].copy(); b = step * 2 + 1
    for _ in range(4):
        n2, d2 = blur(num, b), blur(den, b); g = left & (d2 > 1e-6); out[g] = n2[g] / d2[g]; left &= ~g; b *= 2
    out[left] = 1; return out

def blur(a, k):
    # a box blur, twice, by running sums
    k = int(k) | 1; h = k // 2
    for ax in (0, 1, 0, 1):
        p = np.pad(a, [(h + 1, h) if x == ax else (0, 0) for x in (0, 1)]); c = np.cumsum(p, ax); n = a.shape[ax]
        a = (np.take(c, range(k, k + n), ax) - np.take(c, range(0, n), ax)) / k
    return a

def spread(img, on, n=8):
    # paint past the edges of every chart, so nothing bleeds in from outside
    img, on = img.copy(), on.copy()
    for _ in range(n):
        s, c = np.zeros_like(img), np.zeros(on.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): o = np.roll(on, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1)) * o[..., None]; c += o
        g = ~on & (c > 0); img[g] = s[g] / c[g][:, None]; on |= g
    return img

def bump(h, r, strength):
    gx, gy = np.gradient(h, axis=1), np.gradient(h, axis=0); n = unit(np.stack([-gx * strength, -gy * strength, np.ones_like(h)], -1)); n[~r['on']] = [0, 0, 1]; return n * .5 + .5

def png(path, a):
    a = np.clip(np.asarray(a) * 255 + .5, 0, 255).astype(np.uint8); h, w, c = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    ck = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + ck(b'IDAT', zlib.compress(raw, 6)) + ck(b'IEND', b''))

def save(m, path, size):
    # one vertex per corner, equal ones shared; UV from the top left, as the game has it
    V, I, seen = [], [], {}
    for f in m.faces:
        ids = []
        for p, n, q in zip(f['p'], f['n'], f['px']):
            b = f['bone'] if not isinstance(f['bone'], list) else f['bone'][len(ids)]; k = tuple(np.round(np.r_[p, n, q / size], 5)) + (str(b),)
            if k not in seen: seen[k] = len(V); V.append([*map(float, k[:8]), b])
            ids.append(seen[k])
        for i in range(1, len(ids) - 1): I.append([ids[0], ids[i], ids[i + 1]])
    json.dump(dict(vertices=V, triangles=I), open(path, 'w')); return len(V), len(I)

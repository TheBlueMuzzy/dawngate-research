# Branson's body and shields for the game, from Muzzy's two packs (Champion_GamePack, ChainShields_GamePack).
#   mayapy fit.py <folder with Champion and ChainShields unpacked> <Beryl's work folder> <out folder>
# His body is stood in Renzo's stance (each limb laid along Renzo's), its weights go over to Renzo's bones: his moves drive it.
# Out: <piece>.json (vertices: place, normal, texture place, 4 bones, 4 weights; triangles) + <piece>_D/_N/_S.png, for tomod.js.
import sys; sys.path.insert(0, 'C:/Games/Beryl-Dev/art/heads/py')
import bpy, json, os, struct, zlib, numpy as np
A, BW, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
S = 3.9                                      # his metres -> the game's: 1.91 m becomes 7.4, a big shaper
turn = np.array([[-S, 0, 0], [0, -S, 0], [0, 0, S]])   # his pack looks along -y, the game's shapers along +y
sk = json.load(open(BW + '/src/sculptor.json')); BONES = sk['bones']
def bind(m): M = np.linalg.inv(np.array(m).reshape(4, 4).T); return np.array([M[0, 3], -M[2, 3], M[1, 3]])
R = {b: bind(m) for b, m in zip(BONES, sk['ib'])}
def load(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=A + f)

# ---- the stance ----
load('/Champion/Champion/Champion_WithShields.fbx'); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
P = {b.name: turn @ np.array((rig.matrix_world @ b.head_local)[:]) for b in rig.data.bones}; up = {b.name: b.parent and b.parent.name for b in rig.data.bones}
def move(p, q): M = np.eye(4); M[:3, 3] = np.array(q) - p; return M
def lay(a, b, a2, b2):   # the limb a-b onto a2-b2: the shortest turn, and longer or shorter only along itself
    d, e = b - a, b2 - a2; k = np.linalg.norm(e) / np.linalg.norm(d); d = d / np.linalg.norm(d); e = e / np.linalg.norm(e)
    v = np.cross(d, e); c = d @ e; X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); T = np.eye(3) + X + X @ X / (1 + c)
    M = np.eye(4); M[:3, :3] = T @ (np.eye(3) + (k - 1) * np.outer(d, d)); M[:3, 3] = a2 - M[:3, :3] @ a; W = np.eye(4); W[:3, :3] = T; W[:3, 3] = a2 - T @ a; return M, W
back = {'Spine': -.04, 'Chest': -.1, 'UpperChest': -.18, 'Neck': -.2, 'Head': -.16}   # Renzo leans back a little
M = {'Root': np.eye(4), 'Hips': np.eye(4)}; stiff = {}
for b, y in back.items(): M[b] = move(np.zeros(3), [0, y, .06 if b in ('Neck', 'Head', 'UpperChest') else .03])
for s, r in (('Left', 'L'), ('Right', 'R')):
    g = lambda n: R[n % r]
    sh, el, wr = P[s + 'UpperArm'], P[s + 'LowerArm'], P[s + 'Hand']; to = .5 * (sh + g('arm_1_%s_1')); off = to - g('arm_1_%s_1')
    e2, w2 = g('arm_2_%s_1') + off, g('arm_3_%s_1') + off
    M[s + 'Shoulder'] = .5 * M['UpperChest'] + .5 * move(sh, to); M[s + 'Mantle'] = M[s + 'Shoulder']
    M[s + 'UpperArm'], _ = lay(sh, el, to, e2); M[s + 'LowerArm'], stiff[s] = lay(el, wr, e2, w2)
    hand = stiff[s].copy(); hand[:3, 3] = w2 - hand[:3, :3] @ wr; M[s + 'Hand'] = hand
    hip, kn, an, toe = P[s + 'UpperLeg'], P[s + 'LowerLeg'], P[s + 'Foot'], P[s + 'Toes']
    foot = np.array([*(g('leg_5_%s_1') - toe)[:2], 0]); a2 = an + foot; h2 = hip + (g('leg_1_%s_1') - hip) * [.6, .5, 0]
    k2 = np.array([*g('leg_2_%s_1')[:2], 2.2])   # his own knee is at 1.9, Renzo's at 2.45
    M[s + 'UpperLeg'], _ = lay(hip, kn, h2, k2); M[s + 'LowerLeg'], _ = lay(kn, an, k2, a2); M[s + 'Foot'] = M[s + 'Toes'] = move(np.zeros(3), foot)
def pose(b):
    while b not in M: b = 'UpperChest' if b.startswith('Socket') and 'Back' in b else up[b]
    return M[b]

# ---- whose bone is whose ----
def onto(b, p):
    s = 'L' if b.startswith('Left') else 'R'; o = b.replace('Left', '').replace('Right', '')
    if 'Skirt' in b or b.startswith('Tabard') or o in ('Hips', 'UpperLeg') and p[2] > 2.6:   # no cloth bones there: with the hips above and the legs below. By place, so that the layers never slide over each other
        ss = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, x))); k = .95 * ss((4.1 - p[2]) / 1.35); left = ss((.7 - p[0]) / 1.4); low = .25 * ss((2.3 - p[2]) / 1.2)
        return {'spine_1_C_1': 1 - k, 'leg_1_L_1': k * left * (1 - low), 'leg_1_R_1': k * (1 - left) * (1 - low), 'leg_2_L_1': k * left * low, 'leg_2_R_1': k * (1 - left) * low}
    one = {'Root': 'spine_1_C_1', 'Hips': 'spine_1_C_1', 'Spine': 'spine_2_C_1', 'Chest': 'spine_2_C_1', 'UpperChest': 'spine_3_C_1', 'Neck': 'head_1_C_1', 'Head': 'head_2_C_1', 'Shoulder': 'clavicle_1_%s_1', 'UpperArm': 'arm_1_%s_1',
           'LowerArm': 'arm_2_%s_1', 'UpperLeg': 'leg_1_%s_1', 'LowerLeg': 'leg_2_%s_1', 'Foot': 'leg_3_%s_1', 'Toes': 'leg_5_%s_1'}
    if o in one: return {(one[o] % s if '%' in one[o] else one[o]): 1}
    if o == 'Mantle': return {'spine_3_C_1': .55, 'clavicle_1_%s_1' % s: .45}
    if 'Back' in b and b.startswith('Socket'): return {'spine_3_C_1': 1}
    if b.startswith('Socket'): return {'arm_2_%s_1' % ('L' if 'Left' in b else 'R'): 1}
    return {'arm_3_%s_1' % s: 1}   # hand and fingers: his fist as it is

# ---- meshes ----
def corners(o, place, normal, weights, mats=None):   # one corner for every point with its own normal and texture place
    me = o.data; ul = me.uv_layers[0].data; N = me.corner_normals; me.calc_loop_triangles(); ids, V, T = {}, [], []
    for t in me.loop_triangles:
        if mats is not None and t.material_index != mats: continue
        f = []
        for l in t.loops:
            i = me.loops[l].vertex_index; n = np.array(N[l].vector); uv = ul[l].uv; key = (i, *np.round(n, 2), round(uv[0], 5), round(uv[1], 5))
            if key not in ids: q = normal(i, n); ids[key] = len(V); V.append([*place(i).tolist(), *(q / np.linalg.norm(q)).tolist(), min(1, max(0, uv[0])), min(1, max(0, 1 - uv[1])), *weights(i)])
            f.append(ids[key])
        if len(set(f)) == 3: T.append(f)
    return V, T
def turned(V, T):   # which way round the game wants its triangles: as Beryl's
    p = np.array([v[:6] for v in V]); t = np.array(T); return float(np.sign(np.einsum('ij,ij->i', np.cross(p[t[:, 1], :3] - p[t[:, 0], :3], p[t[:, 2], :3] - p[t[:, 0], :3]), p[t[:, 0], 3:6])).mean())
like = json.load(open(BW + '/art/gauntlet.json')); WANT = turned(like['vertices'], like['triangles']); print('the way round', WANT)
def save(name, V, T):
    if turned(V, T) * WANT < 0: T = [[a, c, b] for a, b, c in T]
    json.dump(dict(vertices=[[round(x, 5) if isinstance(x, float) else x for x in v] for v in V], triangles=T), open('%s/%s.json' % (OUT, name), 'w'))
    p = np.array([v[:3] for v in V]); print(name, len(V), 'corners', len(T), 'triangles', p.min(0).round(2), p.max(0).round(2), 'way', turned(V, T))
o = bpy.data.objects['Champion_LOD1']; mw = turn @ np.array(o.matrix_world)[:3, :3]; mt = turn @ np.array(o.matrix_world)[:3, 3]; names = [g.name for g in o.vertex_groups]
X, J, L = [], [], []
for v in o.data.vertices:
    w = {names[g.group]: g.weight for g in v.groups if g.weight > 1e-4}; tot = sum(w.values()); m = sum(pose(b) * (k / tot) for b, k in w.items()); was = mw @ np.array(v.co) + mt; q = m @ [*was, 1]; L.append(np.linalg.inv(m[:3, :3] @ mw).T); n = L[-1] @ np.array(v.normal)
    q = q[:3] - n / np.linalg.norm(n) * .22 * (w.get('LeftUpperLeg', 0) + w.get('RightUpperLeg', 0)) / tot * min(1, max(0, (was[2] - 2) / .4))
    part = lambda n: sum(k for b, k in w.items() if n in b) / tot; q[1] += -.13 * part('TabardBack') + .1 * part('SkirtBack') * (abs(was[0]) < .6) * min(1, max(0, was[2] - 2)); X.append(q)   # a gap between the back panel and the coat under it; trousers a little thinner under the coat, or they come through it
    r = {}
    for b, k in w.items():
        for c, f in onto(b, was).items(): r[c] = r.get(c, 0) + k / tot * f
    r = sorted(r.items(), key=lambda a: -a[1])[:4]; tot = sum(k for _, k in r); r += [(BONES[0], 0)] * (4 - len(r)); J.append([[BONES.index(b) for b, _ in r], [round(k / tot, 4) for _, k in r]])
# his elbow is much thinner than the arm above it and the bracer below (.19 against .33), which looks wrung out once the arm is straight [M]: the skin there filled out, inside the bracer's opening
FULL, REACH = .3, .38   # how thick (from the middle), and how far up and down the arm from the elbow it fades out
for s in ('Left', 'Right'):
    f = lambda b, q: (M[b] @ [*q, 1])[:3]
    sh, el, wr = f(s + 'UpperArm', P[s + 'UpperArm']), f(s + 'LowerArm', P[s + 'LowerArm']), f(s + 'LowerArm', P[s + 'Hand']); u, d = (el - sh) / np.linalg.norm(el - sh), (wr - el) / np.linalg.norm(wr - el); near = []
    for i, v in enumerate(o.data.vertices):
        w = {names[g.group]: g.weight for g in v.groups}
        if w.get(s + 'UpperArm', 0) + w.get(s + 'LowerArm', 0) < .95 * sum(w.values()): continue
        along = u if w.get(s + 'UpperArm', 0) > w.get(s + 'LowerArm', 0) else d; k = (X[i] - el) @ along
        if -REACH < k < REACH * .5: near.append((i, k, along))
    skin = [X[i] - el - k * a for i, k, a in near if -.2 < k < 0]; mid = np.mean(skin, axis=0)   # the arm's own middle there
    for i, k, a in near:
        out = X[i] - el - k * a - mid; r = np.linalg.norm(out); t = max(0, 1 - abs(k + .08) / REACH); t = t * t * (3 - 2 * t)
        if .02 < r < FULL: X[i] = X[i] + out / r * (FULL - r) * t
for i, m in enumerate(o.data.materials): save({'Champion_Outfit': 'outfit', 'Champion_Head': 'head'}[m.name], *corners(o, lambda i: X[i], lambda i, n: L[i] @ n, lambda i: J[i], i))
worn = {}
for kind in ('Sentinel', 'Sanctum'): o = bpy.data.objects[kind + '_LOD0']; worn[kind] = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) @ turn.T
quarter = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]) * S   # thrown and planted: its face along x
for kind, side in (('Sentinel', 'Right'), ('Sanctum', 'Left')):
    load('/ChainShields/ChainShields/%s.fbx' % kind); get = lambda n: bpy.data.objects['%s_LOD%d' % (kind, n)]; at = lambda o: np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
    a, b = at(get(0)), worn[kind]; ca, cb = a.mean(0), b.mean(0); U, D, Vt = np.linalg.svd((a - ca).T @ (b - cb)); H = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T * S
    print(kind, 'sits on his arm within', np.abs((a - ca) @ H.T + cb - b).max().round(4)); o = get(1); p = at(o); rot = np.array(o.matrix_world.to_3x3().normalized())
    W = stiff[side]; full = W[:3, :3] @ H; q = ((p - ca) @ H.T + cb) @ W[:3, :3].T + W[:3, 3]; bone = [[BONES.index('arm_2_%s_1' % side[0]), 0, 0, 0], [1, 0, 0, 0]]
    save('arm_' + kind.lower(), *corners(o, lambda i: q[i], lambda i, n: full @ rot @ n, lambda i: bone))
    mid = (p.min(0) + p.max(0)) / 2; z = (p - mid) @ quarter.T; save('shield_' + kind.lower(), *corners(o, lambda i: z[i], lambda i, n: quarter @ rot @ n, lambda i: [0]))
    # his barrier (ShieldBarriers pack): the shield's own pivot, so the same way to the arm and to the thrown shield. Sanctum: dome left, rings right on one picture
    load('/barriers/ShieldBarriers/%s_Barrier.fbx' % kind); far, near_, tri, ring, half = [], [], [], [], kind == 'Sanctum'
    arm_ = lambda p: ((p - ca) @ H.T + cb) @ W[:3, :3].T + W[:3, 3]; far_ = lambda p: (p - mid) @ quarter.T
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        p = at(o); q = ((p - ca) @ H.T + cb) @ W[:3, :3].T + W[:3, 3]; z = (p - mid) @ quarter.T; rot = np.array(o.matrix_world.to_3x3().normalized())
        a, t = corners(o, lambda i: q[i], lambda i, n: full @ rot @ n, lambda i: bone); b, _ = corners(o, lambda i: z[i], lambda i, n: quarter @ rot @ n, lambda i: [0])
        for v in a + b:
            if half: v[6] = v[6] / 2 + (0 if 'Dome' in o.name else .5)
        tri += [[k + len(near_) for k in c] for c in t]; near_ += a; far += b; ring += [half and 'Dome' not in o.name] * len(a)
    save('aura_arm_' + kind.lower(), near_, tri); save('aura_far_' + kind.lower(), far, tri)
    marks = np.array([[0, -.3, 0], [0, .7, 0]] + ([[.64 * np.cos(k * np.pi / 4), -.27, .64 * np.sin(k * np.pi / 4)] for k in range(8)] if half else [[x, -.25, z] for x in (-.45, .45) for z in (-.58, .54)]))   # middle, along the axle, the rim (Sentinel: its corners)
    json.dump({'ring': ring, 'arm': arm_(marks).tolist(), 'far': far_(marks).tolist()}, open(OUT + '/aura_%s_marks.json' % kind.lower(), 'w'))

# ---- textures: the game wants colour + glow (alpha), normals with green down, and a shine colour ----
def png(path, a):
    a = np.clip(np.asarray(a) * 255 + .5, 0, 255).astype(np.uint8); h, w, c = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(); ck = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + ck(b'IDAT', zlib.compress(raw, 6)) + ck(b'IEND', b''))
def pic(f, size):
    if not os.path.exists(f): return None
    i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]; bpy.data.images.remove(i); k = w // size
    return a if k <= 1 else a.reshape(size, k, size, k, 3).mean((1, 3))
def uncover(base, ao, name):   # where something lies over it the pack is painted black, and that shows as soon as he moves: the colour round about goes in, piece by piece
    j = json.load(open('%s/%s.json' % (OUT, name))); h, w = ao.shape[:2]; uv = np.array([v[6:8] for v in j['vertices']]) * [w, h]; at = np.array([v[:3] for v in j['vertices']]); tris = np.array(j['triangles'])
    lead = list(range(len(uv)))
    def root(i):
        while lead[i] != i: lead[i] = lead[lead[i]]; i = lead[i]
        return i
    same = {}
    for i in range(len(uv)): lead[root(i)] = root(same.setdefault((*np.round(uv[i], 1), *np.round(at[i], 3)), i))
    for a, b, c in tris: lead[root(a)] = root(b); lead[root(b)] = root(c)
    isl = np.full((h, w), -1); R_ = np.array([root(a) for a in tris[:, 0]])
    for t, r in zip(uv[tris], R_):
        x0, y0 = np.floor(t.min(0)).astype(int) - 1; x1, y1 = np.ceil(t.max(0)).astype(int) + 2; x0, y0 = max(0, x0), max(0, y0); X_, Y_ = np.meshgrid(np.arange(x0, min(w, x1)) + .5, np.arange(y0, min(h, y1)) + .5); a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-6: continue
        u = ((X_ - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y_ - a[1])) / d; v = ((b[0] - a[0]) * (Y_ - a[1]) - (X_ - a[0]) * (b[1] - a[1])) / d; e = 2 / max(4, abs(d) ** .5); k = (u > -e) & (v > -e) & (u + v < 1 + e); isl[y0:y0 + k.shape[0], x0:x0 + k.shape[1]][k] = r
    hid = (ao[..., 0] < .3) & (base.max(2) < .17); hid[int(.16 * h):int(.34 * h), int(.265 * w):int(.375 * w)] = False   # that is his stone mask: its grooves are meant to be dark
    for _ in range(3): hid[1:-1, 1:-1] |= (hid[:-2, 1:-1] | hid[2:, 1:-1] | hid[1:-1, :-2] | hid[1:-1, 2:]) & (ao[1:-1, 1:-1, 0] < .5)
    out, full = base.copy(), 0
    for r in np.unique(R_):
        m = isl == r; hole = m & hid
        if not hole.any(): continue
        if (m & ~hid).sum() < 30: full += 1; continue
        ys, xs = np.where(m); box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); W_ = (m & ~hid)[box].astype(np.float32)[..., None]; C = base[box] * W_; lv = [(C, W_)]
        while max(C.shape[:2]) > 1:
            C, W_ = (np.pad(z, ((0, z.shape[0] % 2), (0, z.shape[1] % 2), (0, 0))) for z in (C, W_)); C, W_ = (z[::2, ::2] + z[1::2, ::2] + z[::2, 1::2] + z[1::2, 1::2] for z in (C, W_)); lv.append((C, W_))
        fill = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)
        for C, W_ in lv[-2::-1]:
            big = fill.repeat(2, 0).repeat(2, 1)[:C.shape[0], :C.shape[1]]; big = np.pad(big, ((0, C.shape[0] - big.shape[0]), (0, C.shape[1] - big.shape[1]), (0, 0)), 'edge'); q = np.pad(big, ((1, 1), (1, 1), (0, 0)), 'edge'); big = (4 * big + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 8; k = np.minimum(1, W_); fill = big * (1 - k) + C / np.maximum(W_, 1e-6) * k
        z = hole[box]; out[box][z] = fill[z] * .85
    print('covered paint filled: %.1f%% of the picture; pieces wholly hidden: %d' % (100 * (hid & (isl >= 0)).mean(), full)); ao = ao.copy(); ao[hid] = np.maximum(ao[hid], .75); return out, ao
CH, SH = A + '/Champion/Champion/textures/Champion_', A + '/ChainShields/ChainShields/textures/'
for name, src, size in (('outfit', CH + 'Outfit', 2048), ('head', CH + 'Head', 1024), ('shield_sentinel', SH + 'Sentinel', 1024), ('shield_sanctum', SH + 'Sanctum', 1024)):
    base, orm, nrm, em = (pic(src + e + '.png', size) for e in ('_BaseColor', '_ORM', '_Normal', '_Emission')); print(name, base.shape, orm.shape, nrm.shape, em is not None)
    ao, rough, metal = orm[..., :1], orm[..., 1:2], orm[..., 2:]
    if name == 'outfit': base, ao = uncover(base, ao, name)
    col = base * (.45 + .55 * ao) * (1 - .25 * metal); glow = np.zeros_like(ao)
    if em is not None: glow = em.max(2, keepdims=True); hot = em / np.maximum(glow, 1e-3); k = np.clip(glow * 1.6, 0, 1); col = col * (1 - k) + hot * k
    shine = (1 - rough) ** 1.3 * ao * ((1 - metal) * .35 + metal * (.35 + base * 1.1)); n = nrm.copy(); n[..., 1] = 1 - n[..., 1]
    png('%s/%s_D.png' % (OUT, name), np.concatenate([col, glow], 2)); png('%s/%s_N.png' % (OUT, name), n); png('%s/%s_S.png' % (OUT, name), shine)
    if name[:6] == 'shield':   # a plain spot of dark metal, for the chain links that spin with it
        g = np.concatenate([col, glow], 2)[:1024 // 16 * 16].reshape(64, 16, 64, 16, 4); m_, v_ = g.mean((1, 3)), g.std((1, 3)).sum(-1); bad = v_ + abs(m_[..., :3].mean(-1) - .33) + 2 * np.ptp(m_[..., :3], axis=-1) + 9 * m_[..., 3]; y_, x_ = np.unravel_index(bad.argmin(), bad.shape)
        json.dump([(x_ + .5) / 64, (y_ + .5) / 64], open('%s/%s_steel.json' % (OUT, name), 'w')); print('steel', m_[y_, x_].round(2)); png('%s/%s_dim_D.png' % (OUT, name), np.concatenate([col * (1 - .55 * np.clip(glow * 1.6, 0, 1)), glow * .1], 2))   # the shield he isn't holding: its light is out
# the barriers' pictures: light on black
B_ = A + '/barriers/ShieldBarriers/textures/'; whole = lambda a: np.concatenate([a, np.ones((*a.shape[:2], 1))], 2)
png(OUT + '/aura_sentinel_D.png', whole(pic(B_ + 'Sentinel_Barrier.png', 1024))); png(OUT + '/aura_sanctum_D.png', whole(np.concatenate([pic(B_ + 'Sanctum_Dome.png', 1024), pic(B_ + 'Sanctum_Ring.png', 1024)], 1)))
# his particle sheet (2 x 2): the ember streak and the four-point star, as light on black
i = bpy.data.images.load(B_ + 'Barrier_Particles.png'); w, h = i.size; a = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]; a = np.repeat((a[..., :1] * a[..., 3:]), 3, 2)
png(OUT + '/mote_sentinel_D.png', whole(a[:h // 2, :w // 2])); png(OUT + '/mote_sanctum_D.png', whole(a[:h // 2, w // 2:]))

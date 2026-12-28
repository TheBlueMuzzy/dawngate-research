# His chain (ThrowChain_GamePack) for the game: mayapy chain.py <folder with the packs> <fit.py's out folder> <Kahgen's vfx_rope_twist picture (.png)>
#   chain_strip.png, chain_wave.png: his links drawn flat, for the thrown shield's chain (the game draws that as a painted strip)
#   link.json + orbit_<kind>_D/_N/_S.png: his link in 3D and one picture with shield (left) and chain (right), for the spin
import sys, os, json; A, OUT, WAVE = sys.argv[1:4]
src = open(os.path.dirname(os.path.abspath(__file__)) + '/fit.py').read(); tools = src[src.index('def png('):src.index('def uncover(')]
sys.path.insert(0, 'C:/Games/Beryl-Dev/art/heads/py'); import bpy, struct, zlib, numpy as np
exec(tools)
P = A + '/ThrowChain/ThrowChain/'; base, orm, nrm = (pic(P + 'textures/Chain_%s.png' % n, 1024) for n in ('BaseColor', 'ORM', 'Normal'))
def mesh(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=P + f); o = next(o for o in bpy.data.objects if o.type == 'MESH'); me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); L = np.linalg.inv(M[:3, :3]).T; N = me.corner_normals; ul = me.uv_layers[0].data; out = []
    for t in me.loop_triangles:
        for l in t.loops: n = L @ np.array(N[l].vector); uv = ul[l].uv; out.append([*(M[:3, :3] @ np.array(me.vertices[me.loops[l].vertex_index].co) + M[:3, 3]), *(n / np.linalg.norm(n)), uv[0], 1 - uv[1]])
    return np.array(out).reshape(-1, 3, 8)
# one link lying along x
T = mesh('ChainLink.fbx'); ids, V, F = {}, [], []
for t in T:
    f = []
    for c in t:
        k = tuple(np.round(c, 4))
        if k not in ids: ids[k] = len(V); V.append([c[2], c[0], c[1], c[5], c[3], c[4], c[6] % 1, c[7] % 1])   # turned, not mirrored
        f.append(ids[k])
    F.append(f)
json.dump(dict(V=np.round(V, 5).tolist(), T=F), open(OUT + '/link.json', 'w')); print('link', len(V), 'corners', len(F), 'triangles')
# the flat strip: three pairs across, seen from between the two links
pair, W, H = mesh('ChainLink_Pair.fbx'), 512, 128; S = 2; w, h = W * S, H * S; step = .1219; k = w / (3 * step); buf = np.full((h, w), -9.); img = np.zeros((h, w, 4)); a = np.pi / 4; eye = np.array([np.cos(a), np.sin(a), 0]); side = np.array([-np.sin(a), np.cos(a), 0]); sun = eye * .7 + side * .7
for n in range(-1, 4):
    for t in pair:
        p = np.stack([(t[:, 2] + (n + .5) * step) * k, h / 2 - t[:, :3] @ side * k * 1.12, t[:, :3] @ eye], 1); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-6: continue
        x0, y0 = np.maximum(0, np.floor(p[:, :2].min(0)).astype(int)); x1, y1 = np.minimum([w, h], np.ceil(p[:, :2].max(0)).astype(int) + 1)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / d; v = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
        q = t[0] + u[..., None] * (t[1] - t[0]) + v[..., None] * (t[2] - t[0]); z = q[..., :3] @ eye; box = (slice(y0, y1), slice(x0, x1)); on = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > buf[box])
        c = base[(q[..., 7] % 1 * 1023).astype(int), (q[..., 6] % 1 * 1023).astype(int)] * 1.6 * (.75 + 1.1 * np.clip(q[..., 3:6] @ sun, 0, 1))[..., None]; buf[box][on] = z[on]; img[box][on] = np.concatenate([c, np.ones_like(c[..., :1])], -1)[on]
print('strip: filled', round(float(img[..., 3].mean()), 2)); m = img.copy(); m[..., :3] *= m[..., 3:]; m = m.reshape(H, S, W, S, 4).mean((1, 3)); m[..., :3] /= np.maximum(m[..., 3:], 1e-3); mean = img[img[..., 3] > 0][:, :3].mean(0); m[..., :3][m[..., 3] == 0] = mean; png(OUT + '/chain_strip.png', m)
# the wave: the same strip bent along the rope of the game's own picture
i = bpy.data.images.load(WAVE); a = np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4)[::-1, :, 3]; rows = np.arange(a.shape[0]) + .5; cy = np.array([(a[:, x] * rows).sum() / max(1e-3, a[:, x].sum()) for x in range(a.shape[1])]) * H / a.shape[0]; cx = (np.arange(a.shape[1]) + .5) * W / a.shape[1]
s_ = np.r_[0, np.cumsum(np.hypot(np.diff(cx), np.diff(cy)))]; thick = 22.; long = 4 * thick; s_ = s_ * (round(s_[-1] / long) * long / s_[-1]); X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); out = np.zeros((H, W, 4)); out[..., :3] = mean
fx = np.interp(np.linspace(0, len(cx) - 1, 4000), np.arange(len(cx)), cx); fy = np.interp(np.linspace(0, len(cx) - 1, 4000), np.arange(len(cx)), cy); fs = np.interp(np.linspace(0, len(cx) - 1, 4000), np.arange(len(cx)), s_); tx, ty = np.gradient(fx), np.gradient(fy)
for y in range(H):
    d2 = (X[y][:, None] - fx) ** 2 + (Y[y][:, None] - fy) ** 2; b = d2.argmin(1); off = np.sign((Y[y] - fy[b]) * tx[b] - (X[y] - fx[b]) * ty[b]) * d2.min(1) ** .5; on = abs(off) < thick / 2; out[y][on] = m[np.clip(((off / thick + .5) * H).astype(int), 0, H - 1), (fs[b] / long % 1 * W).astype(int) % W][on]
png(OUT + '/chain_wave.png', out)
ao, rough, metal = orm[..., :1], orm[..., 1:2], orm[..., 2:]; col = np.clip(base * 1.7 * (.6 + .4 * ao), 0, 1); shine = (1 - rough) ** 1.3 * ao * ((1 - metal) * .35 + metal * (.35 + base * 1.1)); n = nrm.copy(); n[..., 1] = 1 - n[..., 1]
def raw(f): i = bpy.data.images.load(f, check_existing=False); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; return np.array(i.pixels[:], np.float32).reshape(i.size[1], i.size[0], 4)[::-1]
for kind in ('sentinel', 'sanctum'):
    f = lambda s: raw('%s/shield_%s_%s.png' % (OUT, kind, s)); png('%s/orbit_%s_D.png' % (OUT, kind), np.concatenate([f('D'), np.concatenate([col, np.zeros_like(ao)], 2)], 1)); png('%s/orbit_%s_N.png' % (OUT, kind), np.concatenate([f('N')[..., :3], n], 1)); png('%s/orbit_%s_S.png' % (OUT, kind), np.concatenate([f('S')[..., :3], shine], 1))

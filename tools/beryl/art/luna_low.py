# Beryl's head for the game: the locked shape (private beryl-head.json) with fewer triangles - face full of detail, skull and ears plain.
# mayapy luna_low.py <private work folder> <out.json> [triangles]
import sys; sys.path.insert(0, 'C:/Games/Beryl-Dev/art/heads/py')
import bpy, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W, OUT = sys.argv[1:3]; GOAL = int(sys.argv[3]) if len(sys.argv) > 3 else 2900
H = json.load(open(W + '/beryl-head.json')); UV = json.load(open(W + '/../heads/cgtrader/head-uv.json')); V = np.array(H['V']); F = H['F']
def round_chin(V, r=.080, top=6.370):  # Muzzy: "the chin is super pointy from the side". A round front, then level back to the throat, as his side view has it
    V = V.copy(); ax = np.abs(V[:, 0]); side = np.clip((.19 - ax) / .08, 0, 1); side = side * side * (3 - 2 * side); near = (V[:, 1] > .13) & (V[:, 2] < 6.46)
    drop = np.interp(V[:, 1], [.150, .180, .210, .240, .270, .300, .330], [0, .034, .035, .028, .020, .012, .004]); low = np.clip((6.385 - V[:, 2]) / .045, 0, 1); V[:, 2] -= near * drop * low * side
    xs = np.linspace(0, .2, 9); fr = [V[(np.abs(ax - x) < .02) & (np.abs(V[:, 2] - top) < .02) & (V[:, 1] > .2)][:, 1].max(initial=.2) for x in xs]; cy = np.interp(ax, xs, fr) - r; dy, dz = V[:, 1] - cy, V[:, 2] - top; d = np.hypot(dy, dz); k = near & (dy > 0) & (dz < 0) & (d > r)
    s = np.where(k, 1 + (r / np.maximum(d, 1e-6) - 1) * side, 1); V[:, 1] = np.where(k, cy + dy * s, V[:, 1]); V[:, 2] = np.where(k, top + dz * s, V[:, 2]); return V
if 'oldchin' not in sys.argv: V = round_chin(V)
bvh = BVHTree.FromPolygons([Vector(v) for v in V], F); eyes = [BVHTree.FromPolygons([Vector(v) for v in e['V']], e['F']) for e in H['E']]
dirs = [Vector((np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e))) for e in np.radians((-75, -50, -25, 0, 30, 65)) for a in np.radians(np.arange(0, 360, 20))]
def seen(f):  # can this face be seen from anywhere around her?
    p = Vector(V[f].mean(0)); n = Vector(np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]])).normalized()
    return any(d.dot(n) > .05 and bvh.ray_cast(p + n * .0015, d)[0] is None and all(e.ray_cast(p + n * .0015, d)[0] is None for e in eyes) for d in dirs)
n0 = np.array([np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]) for f in F]); c0 = V[np.array(F)].mean(1); out_ = (n0 * (c0 - [0, 0, 6.8])).sum(1); print('faces that point outward: %.2f' % (out_ > 0).mean())
if (out_ > 0).mean() < .5: F = [f[::-1] for f in F]; UV = [u[::-1] for u in UV]
vis = {i for i, f in enumerate(F) if seen(f)}; n_ = len(vis)
for _ in range(2): pts = {a for i in vis for a in F[i]}; vis |= {i for i, f in enumerate(F) if any(a in pts for a in f) and (V[f].mean(0)[2] < 6.45 or abs(V[f].mean(0)[0]) > .24 or V[f].mean(0)[1] > .15)}  # no holes at the neck, ears, lips, nostrils and lids: two rings more
keep = sorted(vis); print('faces', len(F), 'seen from outside', n_, 'kept', len(keep))
me = bpy.data.meshes.new('h'); used = sorted({a for i in keep for a in F[i]}); at = {a: k for k, a in enumerate(used)}; me.from_pydata([V[a] for a in used], [], [[at[a] for a in F[i]] for i in keep]); ul = me.uv_layers.new(name='uv')
for p, i in zip(me.polygons, keep):
    for l, u in zip(p.loop_indices, UV[i]): ul.data[l].uv = u
o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o
g = o.vertex_groups.new(name='thin'); P = V[used]; x, y, z = abs(P[:, 0]), P[:, 1], P[:, 2]
face = np.clip((y - .10) / .10, 0, 1) * np.clip((6.95 - z) / .10, 0, 1) * np.clip((z - 6.28) / .04, 0, 1); fine = np.maximum(np.exp(-((x - .145) / .09) ** 2 - ((z - 6.756) / .045) ** 2), np.exp(-(x / .13) ** 4 - ((z - 6.52) / .10) ** 4)) * (y > .25)
hold = np.clip(.05 + .45 * face + .5 * fine, 0, 1); hold = np.maximum(hold, .9 * (x < .15) * (y > .17) * (z < 6.42) * (z > 6.26)); ear = (x > .315) & (abs(z - 6.69) < .15) & (abs(y + .02) < .12); hold[ear] = .62
for i, w in enumerate(hold): g.add([i], float(1 - w), 'REPLACE')
tri = sum(len(p.vertices) - 2 for p in me.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'thin'; m.vertex_group_factor = 6; m.use_symmetry = True; m.symmetry_axis = 'X'; m.use_collapse_triangulate = True; m.ratio = GOAL / tri
q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q = np.array([v.co[:] for v in q.vertices]); T = [list(p.vertices) for p in q.polygons]; U = [[list(q.uv_layers[0].data[l].uv) for l in p.loop_indices] for p in q.polygons]
d = [bvh.find_nearest(Vector(p))[3] for p in Q]; print('triangles %d -> %d, points %d; off the full shape by %.4f, most %.4f' % (tri, len(T), len(Q), np.mean(d), np.max(d))); c = Q[np.array(T)].mean(1); print('face front %d, ears %d, skull above 6.95 %d, neck below 6.30 %d' % (((c[:, 1] > .15) & (c[:, 2] > 6.3) & (c[:, 2] < 6.95)).sum(), (abs(c[:, 0]) > .33).sum(), (c[:, 2] > 6.95).sum(), (c[:, 2] < 6.3).sum()))
E_ = []
for e in H['E'][:2] if len(H['E'][0]['F']) >= len(H['E'][-1]['F']) else H['E'][-2:]:  # the front half of each eyeball, plain
    q_ = np.array(e['V']); mid = (q_.min(0) + q_.max(0)) / 2; r = (q_[:, 0].max() - q_[:, 0].min()) / 2; E_.append([*mid.tolist(), float(r)])
json.dump(dict(V=Q.round(5).tolist(), T=T, UV=U, E=E_), open(OUT, 'w')); print('eyes', np.round(E_, 3).tolist())

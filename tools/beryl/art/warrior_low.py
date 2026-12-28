# Beryl's head for the game: Muzzy's own head (WarriorHead_GamePack, made from scratch from his turnaround) with fewer triangles.
# mayapy warrior_low.py <private work folder> <out head_low.json> [triangles]   Its textures stay its own: body.py reads them by UV.
import sys; sys.path.insert(0, 'C:/Games/Beryl-Dev/art/heads/py')
import bpy, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W, OUT = sys.argv[1:3]; GOAL = int(sys.argv[3]) if len(sys.argv) > 3 else 3600
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W + '/warrior2/WarriorHead/WarriorHead_LOD1.glb')
place = lambda V: V * [-4.30, -4.30, 4.30] + [0, .023, 5.851]  # chin, crown, nose, eyes and back of the skull land on his turnaround within .01
def read(name):
    o = bpy.data.objects[name]; me = o.data; ul = me.uv_layers[0].data
    return place(np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])), [list(p.vertices) for p in me.polygons], [[list(ul[l].uv) for l in p.loop_indices] for p in me.polygons]
V, F, UV = read('Head_LOD1'); eyes = [read('Eye_L'), read('Eye_R')]
bvh = BVHTree.FromPolygons([Vector(v) for v in V], F); balls = [BVHTree.FromPolygons([Vector(v) for v in v_], f_) for v_, f_, _ in eyes]
dirs = [Vector((np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e))) for e in np.radians((-75, -50, -25, 0, 30, 65)) for a in np.radians(np.arange(0, 360, 20))]
def normal(f): return Vector(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])).normalized()
def seen(f):
    p = Vector(V[f].mean(0)); n = normal(f); return any(d.dot(n) > .05 and bvh.ray_cast(p + n * .0015, d)[0] is None and all(b.ray_cast(p + n * .0015, d)[0] is None for b in balls) for d in dirs)
ids = {}; same = [ids.setdefault(tuple(np.round(v, 5)), len(ids)) for v in V]  # the file splits points along the seams of its unwrapping
low = [i for i, f in enumerate(F) if V[f][:, 2].max() > 6.02]; vis = {i for i in low if seen(F[i])}; n_ = len(vis)
for _ in range(2): pts = {same[a] for i in vis for a in F[i]}; vis |= {i for i in low if any(same[a] in pts for a in F[i])}
keep = sorted(vis); print('faces', len(F), 'above the shoulders', len(low), 'seen', n_, 'kept', len(keep))
P = np.zeros((len(ids), 3)); P[same] = V; used = sorted({same[a] for i in keep for a in F[i]}); at = {a: k for k, a in enumerate(used)}; me = bpy.data.meshes.new('h'); me.from_pydata([P[a] for a in used], [], [[at[same[a]] for a in F[i]] for i in keep]); ul = me.uv_layers.new(name='uv')
for p, i in zip(me.polygons, keep):
    for l, u in zip(p.loop_indices, UV[i]): ul.data[l].uv = u
def thin(me, hold, goal):
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); tri = sum(len(p.vertices) - 2 for p in me.polygons); g = o.vertex_groups.new(name='thin'); [g.add([i], float(1 - w), 'REPLACE') for i, w in enumerate(hold)]
    m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'thin'; m.vertex_group_factor = 6; m.use_symmetry = True; m.symmetry_axis = 'X'; m.use_collapse_triangulate = True; m.ratio = min(1, goal / tri)
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return tri, np.array([v.co[:] for v in q.vertices]), [list(p.vertices) for p in q.polygons], [[list(q.uv_layers[0].data[l].uv) for l in p.loop_indices] for p in q.polygons]
Q = P[used]; x, y, z = abs(Q[:, 0]), Q[:, 1], Q[:, 2]; face = np.clip((y - .10) / .10, 0, 1) * np.clip((6.95 - z) / .10, 0, 1) * np.clip((z - 6.28) / .04, 0, 1)
fine = np.maximum(np.exp(-((x - .145) / .09) ** 2 - ((z - 6.756) / .045) ** 2), np.exp(-(x / .13) ** 4 - ((z - 6.52) / .10) ** 4)) * (y > .25)
hold = np.clip(.05 + .45 * face + .5 * fine, 0, 1); hold = np.maximum(hold, .8 * (x < .15) * (y > .17) * (z < 6.42) * (z > 6.26)); hold[(x > .315) & (abs(z - 6.69) < .15) & (abs(y + .02) < .14)] = .62
tri, q, T, U = thin(me, hold, GOAL); d = [bvh.find_nearest(Vector(p))[3] for p in q]; print('triangles %d -> %d, points %d; off the full shape by %.4f, most %.4f' % (tri, len(T), len(q), np.mean(d), np.max(d)))
c = q[np.array(T)].mean(1); print('face %d, ears %d, skull %d, neck %d; box' % (((c[:, 1] > .1) & (c[:, 2] > 6.3) & (c[:, 2] < 6.95)).sum(), (abs(c[:, 0]) > .33).sum(), (c[:, 2] > 6.95).sum(), (c[:, 2] < 6.3).sum()), q.min(0).round(3), q.max(0).round(3))
E_, EM = [], []
for v, f, u in eyes:
    mid = (v.min(0) + v.max(0)) / 2; r = (v[:, 0].max() - v[:, 0].min()) / 2; E_.append([*mid.tolist(), float(r)]); tr = [(p[0], p[i], p[i + 1], a[0], a[i], a[i + 1]) for p, a in zip(f, u) for i in range(1, len(p) - 1)]
    EM.append(dict(V=v.round(5).tolist(), T=[list(t[:3]) for t in tr], UV=[list(t[3:]) for t in tr]))
json.dump(dict(V=q.round(5).tolist(), T=T, UV=U, E=E_, EM=EM, tex=1), open(OUT, 'w')); print('eyes', np.round(E_, 3).tolist())

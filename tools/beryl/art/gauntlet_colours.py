# The crystals on her gauntlets in each aura's colour, so her arms show which pillar W has ready: python gauntlet_colours.py (needs numpy, Pillow)
# beryl_gauntlet.mesh (from tomod.js) is cut in two by its light: only crystals have any (the picture's alpha).
#   beryl_gauntlet_metal.mesh = all the rest, beryl_crystals.mesh = the crystals, teal, as they were,
#   beryl_crystals_in.mesh = the same a hair smaller: worn by the three colours, so where no script runs (shaper select, cards) the teal ones cover them.
# In a match ability_Beryl_W_Aura shows one colour and hides the rest. Run again after tomod.js.
import os, struct, zlib
import numpy as np
from PIL import Image
art = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../mod/beryl/art/')
IN = .012  # a unit is about an eighth of her height

b = zlib.decompress(open(art + 'beryl_gauntlet.mesh', 'rb').read()[4:], -15); at = 1
for _ in range(b[0]): at += 1 + b[at]
head = b[:at]; nv, nt = struct.unpack_from('<II', b, at); at += 8
V = np.frombuffer(b, np.dtype([('f', '<f4', 8), ('b', 'u1', 8)]), nv, at); T = np.frombuffer(b, '<u2', nt * 3, at + nv * 40).reshape(-1, 3)
im = Image.open(art + 'beryl_gauntlet_d.png'); light = np.asarray(im)[..., 3]; size = light.shape[0]
mid = np.clip((V['f'][T][:, :, 6:8].mean(1) * size).astype(int), 0, size - 1); crystal = light[mid[:, 1], mid[:, 0]] > 8

def save(name, tris, smaller=0):
    use, new = np.unique(tris, return_inverse=True); v = V[use].copy(); v['f'][:, :3] -= v['f'][:, 3:6] * smaller
    raw = head + struct.pack('<II', len(v), len(tris)) + v.tobytes() + new.reshape(-1, 3).astype('<u2').tobytes()
    z = zlib.compressobj(9, zlib.DEFLATED, -15); open(art + name + '.mesh', 'wb').write(b'BBM1' + z.compress(raw) + z.flush()); print(name, len(v), 'corners', len(tris), 'triangles')
save('beryl_gauntlet_metal', T[~crystal]); save('beryl_crystals', T[crystal]); save('beryl_crystals_in', T[crystal], IN)

def coloured(im, hue, sat, bright):
    H, S, L = [np.asarray(c).astype(float) for c in im.convert('RGB').convert('HSV').split()]
    h = (hue + np.clip(H * 360 / 255 - 168, -60, 40) * .25) % 360  # the greener and bluer spots stay a little different
    out = np.stack([h * 255 / 360, np.clip(S / 255 * sat + .22, 0, 1) * 255, np.clip(L * bright, 0, 255)], -1).round().astype(np.uint8)
    return Image.fromarray(out, 'HSV').convert('RGB')
shine = Image.open(art + 'beryl_gauntlet_s.png')
for name, hue, sat, bright in (('speed', 214, 1.2, 1.12), ('heal', 138, 1.1, 1.0), ('attack', 275, 1.05, 1.15)):  # about the pillars' (pillar_colours.py)
    d = coloured(im, hue, sat, bright); d.putalpha(im.getchannel('A').point(lambda x: min(255, int(x * 1.35)))); d.save(art + 'beryl_crystals_%s_d.png' % name)
    coloured(shine, hue, .6, 1).save(art + 'beryl_crystals_%s_s.png' % name)

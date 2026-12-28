# The pillar's crystals in each aura's colour: mayapy pillar_colours.py   (pillar_d.png -> pillar_speed_d.png, pillar_heal_d.png, pillar_attack_d.png)
# Only the teal of the crystals changes; brass, copper and iron stay.
import os, sys; sys.path.insert(0, 'C:/Games/Beryl-Dev/art/depth/py')
from PIL import Image; import numpy as np
art = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../mod/beryl/art/'); im = Image.open(art + 'pillar_d.png').convert('RGBA'); alpha = im.getchannel('A')
H, S, V = [np.asarray(c).astype(float) for c in im.convert('RGB').convert('HSV').split()]; H = H * 360 / 255; S /= 255; V /= 255
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); k = (ss(118, 138, H) * (1 - ss(212, 232, H)) * ss(.10, .22, S))[..., None]
old = np.asarray(im.convert('RGB')).astype(float)
for name, hue, sat, light in (('speed', 214, 1.25, 1.12), ('heal', 146, 1.10, 1.0), ('attack', 275, 1.05, 1.15)):  # as in effects.js
    h = (hue + (H - 168) * .35) % 360; hsv = np.stack([h * 255 / 360, np.clip(S * sat, 0, 1) * 255, np.clip(V * light, 0, 1) * 255], -1).round().astype(np.uint8)
    new = np.asarray(Image.fromarray(hsv, 'HSV').convert('RGB')).astype(float); out = Image.fromarray((old * (1 - k) + new * k).round().astype(np.uint8)); out.putalpha(alpha); out.save(art + 'pillar_%s_d.png' % name); print(name)

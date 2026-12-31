# the thin line of the auras Beryl carries -> mod/beryl/art/ring_thin.png: python ring_thin.py (needs numpy, Pillow)
# like ring_edge the ring lies at 0.92 of the picture; the line is 0.11 m wide on a ring of 10 m, its OUTER side on the true reach
import os, numpy as np
from PIL import Image
S, M = 1024, 4
y, x = np.mgrid[:S * M, :S * M]
r = np.hypot(x - S * M / 2 + .5, y - S * M / 2 + .5) / (S * M / 2) / .92 * 10
a = ((r <= 10) & (r >= 9.89)).astype(float).reshape(S, M, S, M).mean((1, 3))
p = np.full((S, S, 4), 255, 'uint8')
p[..., 3] = (a * 255).astype('uint8')
Image.fromarray(p).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../mod/beryl/art/ring_thin.png'))

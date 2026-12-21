import sys
from PIL import Image
import numpy as np
from scipy import ndimage
im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
r,g,b = im[...,0],im[...,1],im[...,2]
mask = (g > 45) & (g > r + 15) & (g > b + 15)
mask = ndimage.binary_closing(mask, iterations=4)
lab, n = ndimage.label(mask)
cs = ndimage.center_of_mass(mask, lab, range(1, n+1))
sz = ndimage.sum(mask, lab, range(1, n+1))
pts = [(x, y) for (y, x), s in zip(cs, sz) if s > 100]
blue = (b > 90) & (b > r + 30)
ys, xs = np.where(blue)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
print("image", im.shape, "board", x0, x1, y0, y1)
for x, y in sorted(pts, key=lambda p: (p[1], p[0])):
    print(f"{x:6.1f} {y:6.1f} -> {4*(x-x0)/(x1-x0):.3f}, {4*(y-y0)/(y1-y0):.3f}")

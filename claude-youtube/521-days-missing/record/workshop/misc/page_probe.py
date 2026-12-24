import sys, json; sys.path.insert(0, "gfx3")
import numpy as np
from gl import GL, FPS, finish
import shots_page
g = GL(480, 270); f = shots_page.make("v2-06-06", g, 5.7); r = f(0.5, 1)["hdr"]
for (x, y) in [(400, 90), (240, 60), (100, 200), (460, 40)]: print((x, y), np.round(r[y, x], 3))
im = finish(r, 12, exposure=1.0, glow=.2, vig=.26)
for (x, y) in [(400, 90), (240, 60), (100, 200)]: print((x, y), im[y, x])

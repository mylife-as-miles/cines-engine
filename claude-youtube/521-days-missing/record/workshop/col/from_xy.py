# where on the screen does the travelling light stand, for several starting points?  (0..1 from the top left; y > 1 = under the frame)
import sys, numpy as np
sys.path.insert(0, "gfx3")
from gl import Camera, Track, cl, io, ss, mixf
from terrain import place
H = place("huntington")
at = Track((0, (6., -132., 0)), (1.3, (-108., -8., 0)), (2.55, (H[0] + 5, H[1] - 8, 1.)), (3.67, (H[0] + 1, H[1] - 1, 1.4)))
logd = Track((0, np.log(430.)), (1.3, np.log(330.)), (2.55, np.log(205.)), (3.67, np.log(168.)))
head = Track((0, -44.), (1.3, -40.), (2.55, -25.), (3.67, -19.)); pitch = Track((0, 25.), (1.3, 26.), (2.55, 33.), (3.67, 36.)); roll = Track((0, 4.), (1.3, -2.5), (2.55, 0.), (3.67, 0.))
print("huntington", H)
for F, t0, p in (((165., -330.), -.35, 1.45), ((165., -330.), -.3, 1.35), ((180., -350.), -.45, 1.35), ((180., -350.), -.35, 1.25)):
    F = np.array(F); row = []
    for t in (0., .1, .2, .3, .4, .5, .6, .8, 1.0, 1.3, 1.6, 2.0, 2.2, 2.42):
        u = io(cl((t - t0) / (2.42 - t0)), p); q = F + (H - F) * u
        c = Camera(at(t), float(np.exp(logd(t))), head(t), pitch(t), 38, roll(t)); n, w = c.ndc((q[0], q[1], 4.), 16 / 9)
        row.append(f"{t:.1f}:{(n[0]+1)/2:.2f},{(1-n[1])/2:.2f}@{q[0]:.0f},{q[1]:.0f}")
    print(F, t0, p, "  ".join(row))

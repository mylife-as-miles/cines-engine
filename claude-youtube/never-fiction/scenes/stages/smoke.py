"""smoke: proves the render chain works on a new machine (one lamp, one table)."""
import setkit as sk
CAMERAS = {"a": dict(loc=(1.6, -1.8, 1.5), aim=(0, 0, 0.75), lens=35, fstop=4.0)}
EXPOSURE = 0.0
def build(cast=True):
    sk.box("floor", (6, 6, 0.1), (0, 0, -0.05), sk.mat("floor", (0.12, 0.10, 0.09), 0.6))
    sk.box("wall", (6, 0.1, 3), (0, 1.6, 1.5), sk.mat("wall", (0.10, 0.22, 0.24), 0.8))
    sk.box("table", (1.4, 0.7, 0.04), (0, 0, 0.74), sk.mat("wood", (0.30, 0.15, 0.07), 0.45, nodes=sk.wood((0.36, 0.19, 0.09), (0.16, 0.07, 0.03))), bevel=0.004)
    sk.area_light("lamp", (0.3, -0.1, 1.7), (0.25, 0.25), 60, (1.0, 0.78, 0.5))

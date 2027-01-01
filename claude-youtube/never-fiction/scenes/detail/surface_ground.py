"""The ground of the two streets: damp, leaf mould, green film and moss by distance from what stands there (../ground_field.py).

GROUND[stage](cam) lays it and gives back its fields. cameras() adds the near cameras used to look at it; the film does not use them.
"""
import numpy as np

import ground_field as gf


def cameras(stage, m):
    if stage == "drive_night":
        m.CAMERAS["near"] = dict(m.view((2.55, -7.30, 0.80), 66.0, -8.0, 40, 0.0, 5.6, None, state="afternoon"), gold=("side",), final_res=(1280, 720))
    if stage == "pavement":
        d = m.CAMERAS["hedge_day"]
        m.CAMERAS["near"] = dict(d, loc=(5.10, 12.20, 0.95), aim=(6.75, 15.00, 0.16), lens=40, focus=None, shift=(0.0, 0.0))


def drive_night(cam=None):
    import drive_night_street as st
    F = gf.Field((-5.6, -10.6, 14.5, 0.6), ground=st.ground, skip=("leaf", "leaves", "grass", "puddle", "kerb", "tape", "flower", "bouquet", "flag", "joint", "plot", "weed", "shrub", "manhole", "gully", "tyre", "patrol"), on=("flags", "drive", "kerbs"))
    paved = lambda x, y: np.abs(np.abs(st.lane(x, y)[1]) - st.HALF - st.FOOT / 2 - 0.05) < st.FOOT / 2                      # the footways only
    F.pave(("flags",), ("kerb",), ("road",), lambda x, y: st.HALF - np.abs(st.lane(x, y)[1]), seams=("flags", "kerbs"))
    F.weather("flags", "drive concrete", "kerb")
    F.foot("galvanised", "metal paint", "brickwork", "brick", "edging")
    F.cushions(where=(2.6, -9.0, 14.0, -2.0), keep=paved)
    F.grit(2200, where=(1.0, -9.5, 12.5, -2.0))
    F.grit(3600, (0.0014, 0.0050), seed=5, along=F.silt ** 2)                                                 # silt and crumbs in the gutter
    return [F]


def pavement(cam=None):
    import pavement_set as ps
    flags = lambda x, y: ps.ZK + ps.FALL * (x - ps.ROAD)
    F = gf.Field((5.86, 5.0, 7.72, 20.0), ground=flags, cell=0.0075, skip=("leaf", "leaves", "hedge", "flag", "kerb", "bed", "field", "verge"), name="footway", on=("flags", "kerb"))
    F.weather("flag", "granite kerb")
    F.foot("edging", "lamp column", "coursed brick", "brick", "step stone")
    F.cushions()
    F.grit(1500)
    Q = gf.Field((5.3, 5.0, 7.72, 20.0), ground=flags, cell=0.0075, name="far side")                                 # the slabs bring their own damp patches and joints full of dirt: only worn edges, lichen, silt in the gutter
    Q.pave(("flag",), ("granite kerb",), ("blue paver", "asphalt"), lambda x, y: ps.ROAD - x, seams=("flags", "flags far", "kerb"), damp=0.0, seed=12)
    return [F, Q]


GROUND = {"drive_night": drive_night, "pavement": pavement}

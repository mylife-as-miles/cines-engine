"""Who wears what: every garment's cut for its wearer, and how it is finished. See design/BRIEF.md for the people and
cast_spec.json for the colours. Clothes that come from Beyond Engine's own library stay in the editor's package
(cast_spec.json, "outfit"); the ones listed here are cut, sewn and draped by us and take their place."""
import os

import numpy as np

from .jacket import SUITING, jacket
from .top import JERSEY, KNIT, POPLIN, RIB, top
from .trousers import COTTON, trousers
from .wrapcoat import MELTON, wrap_coat

DENIM = dict(weight=380, warp=86, weft=82, shear=56, bend=11, stretch=1.3)
FLANNEL = dict(weight=300, warp=78, weft=74, shear=50, bend=7.5, stretch=1.4)       # soft grey wool trousers
LAMBSWOOL = dict(weight=340, warp=34, weft=26, shear=16, bend=2.6, stretch=0.7)     # a close rib jumper

# what each of our garments takes the place of in the editor's package, and the editor's garments that are worn over ours
REPLACES = {"trousers": ("oxfordTrousers", "cargo", "berryFlares", "paddockFlares"), "top": ("knitCrew", "longTee", "tourTee"),
            "coat": ("oxfordCoat",), "shirt": ("checkShirt",), "jacket": ("motoJacket",)}
OUTSIDE = ("hoodie",)


def replaced(g, names):
    """g: what the package says about one of the editor's garments (its id and type)."""
    return any(t in (g["id"], g["type"]) for n in names for t in REPLACES.get(n, ()))


COARSE = float(os.environ.get("COARSE", "1"))                   # a quick look: COARSE=1.4 sews with larger triangles

# innermost first; "over" (below) says what each garment is draped over
WEARS = {
    "maria": ["trousers", "top", "coat"],
    "student": ["trousers"],
}


def _jacket(w, pads=0.026, room=0.004, over=("trousers",), **k):
    g = jacket(w, **{"spacing": 0.0125 * COARSE, **k})
    pad = room + w.hollows(w.crotch + 0.05, w.armpit + 0.10) + w.shoulder_pads(pads) + w.neck_wrap()
    h = g.info["half"]
    near = [(("front_l", h, y), ("front_r", h, y), 0.007, 12.0) for y in g.button_y]
    return dict(pattern=g, pad=pad, near=near, over=list(over))


def _wrap(w, over=(), room=0.007, pads=0.007, tie=0.115, baste=True, **k):
    """The belted coat. tie: how much longer than the waist under it the belt is once it is knotted."""
    g = wrap_coat(w, **{"spacing": 0.0135 * COARSE, **k})
    i = g.info
    pad = room + w.hollows(w.crotch + 0.05, w.armpit + 0.10) + w.shoulder_pads(pads) + w.neck_wrap(0.004)
    h, zb = i["half"], i["waist"]
    # the right front over the left: where they cross they are caught together at the belt and a little lower
    near = [(("front_r", h + d, y), ("front_l", h - d, y), 0.009, 9.0) for d, y in ((0.095, zb), (0.0, zb), (0.095, zb - 0.16))]
    if baste:                                                  # standing still the vent hangs shut
        v = np.array(g.pieces["back_l"].edges["vent"])
        v = v[np.argsort(v[:, 1])]
        for y in np.linspace(i["hem"] + 0.03, v[:, 1].max() - 0.02, 5):
            x = float(np.interp(y, v[:, 1], v[:, 0]))
            near.append((("back_l", x, y), ("back_r", x, y), 0.007, 5.0))
    out = dict(pattern=g, pad=pad, near=near, over=list(over))
    if "belt" in i:
        L0 = i["belt"]["length"]
        half_at = lambda e, y: float(np.interp(-y, -np.asarray(e)[:, 1], np.asarray(e)[:, 0]))  # noqa: E731
        bk, sd = g.pieces["back_l"].edges, g.pieces["side_l"].edges
        side_b = np.vstack([v for n, v in bk.items() if n.startswith("side")])
        front = np.vstack([v for n, v in sd.items() if n.startswith("front")])
        cbk = np.vstack([v for n, v in bk.items() if n.startswith("cb")])
        o = lambda e: e[np.argsort(-e[:, 1], kind="stable")]   # noqa: E731
        side_b, front, cbk = o(side_b), o(front), o(cbk)
        wb = half_at(side_b, zb) - half_at(cbk, zb)
        ws = half_at(front, zb) - i["side_x"]
        whole = wb + ws + h - i["side_f"]
        loops = [(("belt", 0.0, 0.0), ("back_l", half_at(cbk, zb), zb), 0.004, 14.0)]
        for sg, s in ((1, "l"), (-1, "r")):
            loops.append((("belt", sg * wb / whole * L0 / 2, 0.0), (f"back_{s}", half_at(side_b, zb), zb), 0.004, 20.0))
            loops.append((("belt", sg * (wb + ws) / whole * L0 / 2, 0.0), (f"side_{s}", half_at(front, zb), zb), 0.004, 14.0))
        out.update(belt=("belt", w.girth(zb) + tie), loops=loops)
        i["tied"] = out["belt"][1]
    return out


def _trousers(w, **k):
    g = trousers(w, **{"spacing": 0.0135 * COARSE, **k})
    return dict(pattern=g, pad=np.full(len(w.P), 0.0015) + w.hollows(w.crotch + 0.02, g.info["top"] + 0.06, 0.02) + w.shoe_pads())


def _shirt(w, buttons=6, first=0.065, **k):
    """A collared shirt. Its collar's fall is turned over the stand in finish.py."""
    g = top(w, **{"name": "shirt", "spacing": 0.013 * COARSE, "opening": 0.018, "stand": 0.034, "collar": {}, "tuck": True, "hem": w.waist, **k})
    h, y0 = g.info["half"], g.info["cf_neck"][1]
    ys = y0 - first - np.arange(buttons) * 0.088
    ys = ys[ys > g.info["hem"] + 0.02]
    g.info["button_y"] = ys.tolist()
    near = [(("front_l", h, y), ("front_r", h, y), 0.006, 12.0) for y in ys]
    return dict(pattern=g, pad=np.full(len(w.P), 0.001) + w.hollows(w.waist, w.armpit + 0.05, 0.02), near=near)


def _top(w, over=(), room=0.001, hollow=0.025, **k):
    g = top(w, **{"spacing": 0.013 * COARSE, **k})
    return dict(pattern=g, pad=room + w.hollows(w.crotch, w.armpit + 0.08, hollow), over=list(over))


CUT = {
    ("maria", "trousers"): lambda w: _trousers(w, crease=False, cloth=FLANNEL, hem=0.030, hem_width=0.285, knee_width=0.275, seat_ease=0.12),
    ("maria", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, cloth=LAMBSWOOL, chest_ease=0.14, waist_ease=0.16,
                                     hip_ease=0.06, hem=w.crotch + 0.075, stand=0.022, stand_fit=0.90, stand_cloth=RIB, front_low=0.006,
                                     neck_stays=True, shoulder=0.020, arm_drop=0.020, arm_ease=0.10, wrist=0.235, cuff=(0.185, 0.065)),
    ("maria", "coat"): lambda w: _wrap(w),
    ("student", "trousers"): lambda w: _trousers(w, crease=False, cloth=DENIM, hem=0.035, hem_width=0.215, knee_width=0.225, seat_ease=0.075),
}


def garment(w, name):
    return CUT[w.cid, name](w)


def _finish():
    """How each garment is finished: colour key, fabric, thickness, and the function that adds its details."""
    import finish as f

    wool = dict(key="trousers", kind="flannel", thick=0.0018, margin=0.07, details=lambda g, x: f.finish_trousers(g))
    jeans = dict(key="trousers", kind="denim", thick=0.0016, margin=0.07, details=lambda g, x: f.finish_trousers(g, casual=True))
    return {
        ("maria", "trousers"): wool,
        ("maria", "top"): dict(key="top", kind="rib", thick=0.0026, margin=0.10, whole=True, neck_fair=0.035, trim=("stand", "cuff_l", "cuff_r"), details=lambda g, x: f.finish_top(g, key="top", kind="rib")),
        ("maria", "coat"): dict(key="coat", kind="coat", thick=0.0038, under=0.003, smooth=2, snug=False, prepare=f.wrap_ready, details=lambda g, x: f.finish_wrap(g, x)),
        ("student", "trousers"): jeans,
    }


class _Lazy(dict):
    def __missing__(self, k):
        self.update(_finish())
        return dict.__getitem__(self, k)


FINISH = _Lazy()
del SUITING, POPLIN, JERSEY, KNIT, COTTON, MELTON

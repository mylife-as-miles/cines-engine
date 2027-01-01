"""Who wears what: every garment's cut for its wearer, and how it is finished. See design/BRIEF.md for the people and
cast_spec.json for the colours. Clothes that come from Beyond Engine's own library stay in the editor's package
(cast_spec.json, "outfit"); the ones listed here are cut, sewn and draped by us and take their place."""
import os

import numpy as np

from .jacket import jacket
from .top import JERSEY, KNIT, RIB, hood_down, top
from .trousers import COTTON, trousers
from .wrapcoat import MELTON, wrap_coat

DENIM = dict(weight=380, warp=86, weft=82, shear=56, bend=11, stretch=1.3)
FLANNEL = dict(weight=300, warp=78, weft=74, shear=50, bend=7.5, stretch=1.4)       # soft grey wool trousers
LAMBSWOOL = dict(weight=380, warp=34, weft=26, shear=16, bend=6.5, stretch=0.7)     # a close rib jumper, thick enough to hang in wide folds

FLEECE = dict(weight=300, warp=52, weft=44, shear=30, bend=4.6, stretch=0.9)        # joggers
SWEAT = dict(weight=340, warp=54, weft=46, shear=31, bend=6.5, stretch=0.9)         # a brushed sweatshirt
WOOLKNIT = dict(weight=420, warp=30, weft=22, shear=14, bend=4.2, stretch=0.7)      # a big soft cardigan
SHELL = dict(weight=250, warp=88, weft=86, shear=62, bend=9, stretch=1.3)           # a lined rain jacket
PADDED = dict(weight=420, warp=80, weft=78, shear=56, bend=24, stretch=1.4)         # wadding between two nylons
SCRUBS = dict(weight=210, warp=88, weft=86, shear=60, bend=11.0, stretch=1.3)        # washed poly-cotton

COARSE = float(os.environ.get("COARSE", "1"))                   # a quick look: COARSE=1.4 sews with larger triangles

# innermost first; "over" (below) says what each garment is draped over
WEARS = {
    "maria": ["trousers", "top", "coat"],
    "student": ["trousers", "hoodie"],
    "partner": ["trousers", "top"],
    "friend": ["trousers", "top", "cardigan"],
    "guest": ["trousers", "jacket"],
    "officer_a": ["trousers", "jacket"],
    "officer_b": ["trousers", "jacket"],
    "nurse": ["trousers", "top"],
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
    if baste and "vent" in g.pieces["back_l"].edges:           # standing still the vent hangs shut
        v = np.array(g.pieces["back_l"].edges["vent"])
        v = v[np.argsort(v[:, 1])]
        for y in np.linspace(i["hem"] + 0.03, v[:, 1].max() - 0.02, 5):
            x = float(np.interp(y, v[:, 1], v[:, 0]))
            near.append((("back_l", x, y), ("back_r", x, y), 0.007, 5.0))
    soft = lambda n, q: n.startswith("sleeve") | ((q[:, 1] > zb - 0.045) & n.startswith(("back", "side")))      # noqa: E731
    out = dict(pattern=g, pad=pad, near=near, over=list(over), fine=dict(at=0.7, where=soft, bend=0.5))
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


def _hoodie(w, over=("trousers",), room=0.003, **k):
    """A hooded sweatshirt, closed in front: sewn with the hood up, which is then pushed back off the head."""
    g = top(w, **{"name": "hoodie", "spacing": 0.0135 * COARSE, "opening": None, "cloth": SWEAT, "hood": {}, **k})
    return dict(pattern=g, pad=room + w.hollows(w.crotch + 0.03, w.armpit + 0.10), over=list(over))


def _zipped(w, over=("trousers",), room=0.004, **k):
    """A jacket closed with a zip up to its stand collar."""
    g = top(w, **{"name": "jacket", "spacing": 0.0135 * COARSE, "opening": 0.008, "stand": 0.055, "stand_fit": 1.0, "front_low": 0.012, **k})
    h = g.info["half"]
    ys = np.arange(g.info["hem"] + 0.03, g.info["cf_neck"][1] - 0.01, 0.055)
    near = [(("front_l", h, y), ("front_r", h, y), 0.006, 14.0) for y in ys]
    return dict(pattern=g, pad=room + w.hollows(w.crotch, w.armpit + 0.10) + w.neck_wrap(0.004), near=near, over=list(over))


def _officer(w, **k):
    return _zipped(w, **{"cloth": SHELL, "chest_ease": 0.24, "waist_ease": 0.30, "hip_ease": 0.20, "hem": w.crotch - 0.055, "shoulder": 0.022, "arm_drop": 0.035,
                         "arm_ease": 0.16, "wrist": 0.265, "stand": 0.060, **k})


CUT = {
    ("maria", "trousers"): lambda w: _trousers(w, crease=False, cloth=FLANNEL, hem=0.040, hem_width=0.262, knee_width=0.258, seat_ease=0.17),
    ("maria", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, cloth=LAMBSWOOL, chest_ease=0.14, waist_ease=w.girth(w.seat) - w.girth(w.waist) + 0.07,
                                     hip_ease=0.15, hem=w.crotch + 0.028, stand=0.022, stand_fit=0.90, stand_cloth=RIB, front_low=0.006,
                                     neck_stays=True, shoulder=0.020, arm_drop=0.020, arm_ease=0.10, wrist=0.235, cuff=(0.185, 0.065)),
    ("maria", "coat"): lambda w: _wrap(w, over=["trousers", "top"], tie=0.135, belt_width=0.052, belt_slack=0.050, hem=0.200, sleeve_end=0.060, bicep=0.470, vent=0,
                                      cloth=dict(MELTON, bend=13)),
    ("partner", "trousers"): lambda w: _trousers(w, crease=False, cloth=FLEECE, hem=0.020, hem_width=0.170, knee_width=0.215, seat_ease=0.13),
    ("partner", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, cloth=KNIT, chest_ease=0.15, waist_ease=0.20, hip_ease=0.05, hem=w.crotch + 0.045,
                                       stand=0.024, stand_fit=0.90, stand_cloth=RIB, front_low=0.006, neck_stays=True, shoulder=0.018, arm_drop=0.022, arm_ease=0.11,
                                       wrist=0.26, cuff=(0.200, 0.065)),
    ("friend", "trousers"): lambda w: _trousers(w, crease=False, cloth=FLEECE, hem=0.020, hem_width=0.215, knee_width=0.220, seat_ease=0.10),
    ("friend", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, sleeves=False, cloth=JERSEY, chest_ease=0.09, waist_ease=0.13, hip_ease=0.08,
                                      hem=w.crotch + 0.05, stand=0.018, stand_fit=0.90, stand_cloth=RIB, front_low=0.012, neck_stays=True),
    ("friend", "cardigan"): lambda w: _top(w, over=["trousers", "top"], room=0.003, name="cardigan", opening=-0.020, vneck=w.armpit - 0.07, cloth=WOOLKNIT, chest_ease=0.32,
                                           waist_ease=0.40, hip_ease=0.30, hem=w.crotch - 0.110, back_drop=0.012, neck_seat=0.018, round_front=0.030, cuff=(0.205, 0.080),
                                           wrist=0.31, arm_ease=0.17, shoulder=0.045, arm_drop=0.050),
    ("guest", "trousers"): lambda w: _trousers(w, crease=False, cloth=DENIM, hem=-0.008, hem_width=0.190, knee_width=0.212, seat_ease=0.085),
    ("guest", "jacket"): lambda w: _zipped(w, cloth=PADDED, chest_ease=0.24, waist_ease=0.28, hip_ease=0.14, hem=w.crotch - 0.020, shoulder=0.016, arm_drop=0.030, arm_ease=0.17,
                                           wrist=0.255, stand=0.066, room=0.006),
    ("officer_a", "trousers"): lambda w: _trousers(w, crease=False, cloth=COTTON, hem=0.030, hem_width=0.215, knee_width=0.230, seat_ease=0.095),
    ("officer_a", "jacket"): lambda w: _officer(w),
    ("officer_b", "trousers"): lambda w: _trousers(w, crease=False, cloth=COTTON, hem=0.030, hem_width=0.205, knee_width=0.220, seat_ease=0.085),
    ("officer_b", "jacket"): lambda w: _officer(w, hip_ease=0.16),
    ("nurse", "trousers"): lambda w: _trousers(w, crease=False, cloth=SCRUBS, hem=0.030, hem_width=0.225, knee_width=0.235, seat_ease=0.12),
    ("nurse", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, cloth=SCRUBS, chest_ease=0.18, waist_ease=w.girth(w.seat) - w.girth(w.waist) + 0.10, hip_ease=0.15,
                                     hem=w.crotch - 0.020, front_low=0.020, shoulder=0.008, arm_ease=0.14, wrist=0.40, sleeve_length=0.245, slit=0.085),
    ("student", "hoodie"): lambda w: _hoodie(w, chest_ease=0.19, waist_ease=0.27, hip_ease=0.13, hem=w.crotch + 0.075, hem_band=(0.86, 0.062), front_low=0.022,
                                             shoulder=0.026, arm_drop=0.034, arm_ease=0.13, wrist=0.262, cuff=(0.198, 0.066), past=0.030, neck_stays=True),
    ("student", "trousers"): lambda w: _trousers(w, crease=False, cloth=DENIM, hem=0.032, hem_width=0.198, knee_width=0.212, seat_ease=0.065),
}


def garment(w, name):
    return CUT[w.cid, name](w)


def _finish():
    """How each garment is finished: colour key, fabric, thickness, and the function that adds its details."""
    import finish as f

    wool = dict(key="trousers", kind="flannel", thick=0.0018, margin=0.07, details=lambda g, x: f.finish_trousers(g))
    jeans = dict(key="trousers", kind="denim", thick=0.0016, margin=0.07, details=lambda g, x: f.finish_trousers(g, casual=True))
    soft = dict(laid=True, key="trousers", kind="jersey", thick=0.0018, margin=0.07)
    work = dict(jeans, kind="cotton", laid=True)
    hivis = dict(key="jacket", kind="shell", thick=0.0018, folds=dict(high=1.1, size=0.95), off=0.006, under=0.003, smooth=2, details=lambda g, x: f.finish_jacket_shell(g, tapes=((0.16, 0.285), (0.52, 0.645))))
    return {
        ("maria", "trousers"): dict(wool, laid=True, hips=True),
        ("maria", "top"): dict(key="top", kind="rib", thick=0.0026, cuffs_to=dict(l=-0.018, r=-0.018), margin=0.10, whole=True, neck_fair=0.035, trim=("stand", "cuff_l", "cuff_r"), details=lambda g, x: f.finish_top(g, key="top", kind="rib")),
        ("maria", "coat"): dict(key="coat", kind="coat", thick=0.0038, under=0.003, smooth=2, snug=False, prepare=f.wrap_ready, details=lambda g, x: f.finish_wrap(g, x)),
        ("student", "trousers"): jeans,
        ("student", "hoodie"): dict(key="hoodie", kind="sweat", thick=0.0034, under=0.003, smooth=2, even_seams=True, folds={}, cuffs_to=dict(l=-0.016, r=-0.027), dressed=dict(trolley=dict(l=0.0035), trolley2=dict(l=0.0035)), trim=("cuff_l", "cuff_r", "hem_band")),
        ("partner", "trousers"): dict(soft, low=0.088), ("friend", "trousers"): soft,
        ("partner", "top"): dict(key="top", kind="knit", thick=0.0026, folds=dict(high=0.85, size=1.15), cuffs_to=dict(l=-0.020, r=-0.020), smooth=2, margin=0.10, whole=True, neck_fair=0.035, trim=("stand", "cuff_l", "cuff_r"), prepare=f.ribbed),
        ("friend", "top"): dict(key="top", kind="jersey", thick=0.0012, margin=0.10, neck_fair=0.035, trim=("stand",)),
        ("friend", "cardigan"): dict(key="cardigan", kind="knit", thick=0.0036, cuffs_to=dict(l=-0.016, r=-0.022), smooth=2, trim=("cuff_l", "cuff_r"), set_in=dict(roll=0.0006, sink=0.0010),
                                     details=lambda g, x: f.finish_cardigan(g, width=0.050)),
        ("guest", "trousers"): dict(work, kind="work", thick=0.0020, low=0.034), ("officer_a", "trousers"): work, ("officer_b", "trousers"): work, ("nurse", "trousers"): dict(soft, kind="scrubs", thick=0.0014),
        ("guest", "jacket"): dict(pits=True, key="jacket", kind="padded", thick=0.0040, off=0.006, under=0.003, smooth=2, prepare=f.quilted, details=lambda g, x: f.finish_jacket_shell(g)),
        ("officer_a", "jacket"): hivis, ("officer_b", "jacket"): hivis,
        ("nurse", "top"): dict(short=True, key="top", kind="scrubs", thick=0.0012, folds=dict(high=0.85, size=1.2, pull=0, stack=0, elbows=0, waist=3), margin=0.10, neck_fair=0.030, details=lambda g, x: f.finish_top(g, key="top", kind="scrubs", width=0.018)),
    }


class _Lazy(dict):
    def __missing__(self, k):
        self.update(_finish())
        return dict.__getitem__(self, k)


FINISH = _Lazy()

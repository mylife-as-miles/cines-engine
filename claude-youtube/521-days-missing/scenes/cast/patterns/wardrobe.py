"""Who wears what: every garment's cut for its wearer, and how it is finished. See design/CAST.md for the brief."""
import numpy as np

from .jacket import SUITING, jacket
from .top import JERSEY, KNIT, POPLIN, RIB, top
from .trousers import COTTON, trousers

MELTON = dict(weight=480, warp=88, weft=86, shear=66, bend=26, stretch=1.6)
TWILL = dict(weight=165, warp=84, weft=80, shear=50, bend=3.6, stretch=1.2)          # a uniform shirt
CREPE = dict(weight=130, warp=74, weft=70, shear=38, bend=1.6, stretch=1.1)          # a blouse

# innermost first; "over" (below) says what each garment is draped over
WEARS = {
    "agent_a": ["shirt", "trousers", "jacket"],
    "agent_b": ["shirt", "trousers", "jacket"],
    "agent_c": ["shirt", "trousers", "jacket"],
    "parent": ["trousers", "top", "cardigan"],
    "deputy": ["shirt", "trousers"],
    "mother": ["trousers", "top", "coat"],
}

SHOES = {
    "agent_a": dict(model="shoes03"),
    "agent_b": dict(model="shoes03", low=0.86, toe=0.018, side=0.008),
    "agent_c": dict(model="shoes03"),
    "parent": dict(model="shoes04", low=0.85),
}                                                                # the others wear the editor's plain boots (wardrobe.json)


def _jacket(w, pads=0.026, room=0.004, over=("trousers",), lay=(), baste=False, **k):
    g = jacket(w, **{"spacing": 0.0125, **k})
    pad = room + w.hollows(w.crotch + 0.05, w.armpit + 0.10) + w.shoulder_pads(pads) + w.neck_wrap()
    h = g.info["half"]
    # buttoned but for the last, whose fronts still hang one over the other
    n = len(g.button_y)
    near = [(("front_l", h, y), ("front_r", h, y), 0.007, 12.0 if i < n - 1 else 5.0) for i, y in enumerate(g.button_y)]
    if baste:                                                  # a long coat's vent, held shut by a few loose stitches
        v = np.array(g.pieces["back_l"].edges["vent"])
        for y in np.linspace(g.info["hem"] + 0.03, v[:, 1].max() - 0.02, 5):
            x = float(np.interp(-y, *(-v[np.argsort(-v[:, 1])][:, 1], v[np.argsort(-v[:, 1])][:, 0])))
            near.append((("back_l", x, y), ("back_r", x, y), 0.007, 6.0))
    low = g.info["hem"]                                        # sitting down, the skirt of these fronts is laid on the thigh
    g.guides = [(f"front_{sd}", lambda P: (P[:, 1] < low + 0.022) | ((P[:, 0] > h - 0.012) & (P[:, 1] < low + 0.11))) for sd in lay]
    return dict(pattern=g, pad=pad, near=near, over=list(over))


def _trousers(w, **k):
    g = trousers(w, **k)
    return dict(pattern=g, pad=np.full(len(w.P), 0.0015) + w.hollows(w.crotch + 0.02, g.info["top"] + 0.06, 0.02) + w.shoe_pads())


def _shirt(w, buttons=6, first=0.065, **k):
    """A collared shirt. Its collar's fall is turned over the stand in finish.py."""
    g = top(w, **{"name": "shirt", "opening": 0.018, "stand": 0.034, "collar": {}, "tuck": True, "hem": w.waist, **k})
    h, y0 = g.info["half"], g.info["cf_neck"][1]
    ys = y0 - first - np.arange(buttons) * 0.088
    ys = ys[ys > g.info["hem"] + 0.02]
    g.info["button_y"] = ys.tolist()
    near = [(("front_l", h, y), ("front_r", h, y), 0.006, 12.0) for y in ys]
    return dict(pattern=g, pad=np.full(len(w.P), 0.001) + w.hollows(w.waist, w.armpit + 0.05, 0.02), near=near)


def _top(w, over=(), room=0.001, hollow=0.025, **k):
    g = top(w, **k)
    return dict(pattern=g, pad=room + w.hollows(w.crotch, w.armpit + 0.08, hollow), over=list(over))


CUT = {
    ("agent_a", "shirt"): lambda w: _shirt(w, sleeves=False),
    ("agent_a", "jacket"): lambda w: _jacket(w, lay="r"),
    ("agent_a", "trousers"): lambda w: _trousers(w),
    ("agent_b", "shirt"): lambda w: _top(w, name="shirt", opening=None, sleeves=False, tuck=True, hem=w.waist, cloth=CREPE,
                                         chest_ease=0.10, waist_ease=0.12, neck=0.078, front_low=0.022, back_drop=0.014),
    ("agent_b", "jacket"): lambda w: _jacket(w, womens=True, pads=0.012, shoulder=0.004, chest_ease=0.095, waist_ease=0.060, seat_ease=0.060, flare_out=0.0,
                                             lapel=0.074, hem=w.crotch - 0.012, sleeve_ease=0.075, wrist=0.210, buttons=2, vent=0.15),
    ("agent_b", "trousers"): lambda w: _trousers(w, hem_width=0.20, knee_width=0.215, seat_ease=0.075),
    ("agent_c", "shirt"): lambda w: _shirt(w, sleeves=False, collar=dict(apart=0.007), first=0.055),
    ("agent_c", "jacket"): lambda w: _jacket(w, chest_ease=0.125),
    ("agent_c", "trousers"): lambda w: _trousers(w),
    ("parent", "trousers"): lambda w: _trousers(w, crease=False, cloth=COTTON, hem_width=0.205, knee_width=0.225, seat_ease=0.085),
    ("parent", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, sleeves=False, cloth=JERSEY, chest_ease=0.09,
                                      waist_ease=0.13, hip_ease=0.09, hem=w.crotch + 0.055, stand=0.017, stand_fit=0.90, stand_cloth=RIB,
                                      front_low=0.012, neck_stays=True),
    ("parent", "cardigan"): lambda w: _top(w, over=["trousers", "top"], room=0.002, name="cardigan", opening=-0.010,
                                           vneck=w.armpit - 0.02, cloth=KNIT, chest_ease=0.13, waist_ease=0.19, hip_ease=0.13,
                                           hem=w.crotch + 0.030, back_drop=0.012, neck_seat=0.016, round_front=0.055,
                                           cuff=(0.185, 0.06), wrist=0.225, arm_ease=0.10, shoulder=0.006),
    ("deputy", "shirt"): lambda w: _shirt(w, cloth=TWILL, sleeves=True, cuff=(0.235, 0.062), wrist=0.27, arm_ease=0.11, chest_ease=0.14,
                                          waist_ease=0.13),
    ("deputy", "trousers"): lambda w: _trousers(w),
    ("mother", "trousers"): lambda w: _trousers(w, crease=False, cloth=COTTON, hem_width=0.20, knee_width=0.22, seat_ease=0.085),
    ("mother", "top"): lambda w: _top(w, over=["trousers"], name="top", opening=None, sleeves=False, cloth=JERSEY, chest_ease=0.10,
                                      waist_ease=0.14, hip_ease=0.10, hem=w.crotch + 0.06, stand=0.045, stand_fit=0.96, stand_cloth=RIB,
                                      neck_stays=True),
    ("mother", "coat"): lambda w: _jacket(w, over=["trousers", "top"], room=0.006, pads=0.009, cloth=MELTON, spacing=0.0145, womens=True,
                                          chest_ease=0.20, waist_ease=0.24, seat_ease=0.25, hem=w.J["calf_l"][2] - 0.02, lapel=0.088, buttons=3,
                                          vent=0.30, baste=True, sleeve_ease=0.13, wrist=0.30, collar_off=0.020),
}


def garment(w, name):
    return CUT[w.cid, name](w)


def _finish():
    """How each garment is finished: colour key, fabric, thickness, and the function that adds its details."""
    import finish as f

    def suit_shirt(g, x, tie=False, collar=True, past=0.004, **k):
        a, b = f.finish_shirt(g, **k) if collar else f.finish_top(g)
        j = x["others"]["jacket"]
        c, d = f.cuffs(j, x["body"], x["joints"], past=past) if collar else ([], [])    # a blouse's sleeve ends inside the jacket's
        if tie:
            a = [q for q in a if q["name"] != "placket"]
            a, b = a + f.neck_tie(g, reach=j.info["break_y"] - 0.004), []    # the tie hangs over the shirt's buttons
        return a + c, b + d
    shirt = lambda **k: dict(key="shirt", kind="shirt", thick=0.0011, details=lambda g, x: suit_shirt(g, x, **k))  # noqa: E731
    suit = lambda **k: dict(key="jacket", kind="suit", thick=0.0026, smooth=2, set_in=dict(roll=0.0016) if k.get("womens") else {}, details=lambda g, x: f.finish_jacket(g, **k))  # noqa: E731
    trews = dict(key="trousers", kind="suit", thick=0.0018, margin=0.07, details=lambda g, x: f.finish_trousers(g))
    casual = dict(trews, kind="cotton", details=lambda g, x: f.finish_trousers(g, casual=True))
    tee = dict(key="top", kind="jersey", thick=0.0012, margin=0.10, neck_fair=0.035, trim=("stand",))
    return {
        ("agent_a", "shirt"): shirt(tie=True), ("agent_a", "trousers"): trews, ("agent_a", "jacket"): suit(),
        ("agent_b", "shirt"): dict(shirt(collar=False), neck_fair=0.040, margin=0.045, cut=0.068), ("agent_b", "trousers"): trews, ("agent_b", "jacket"): dict(suit(womens=True, cuff_buttons=0), set_in=dict(roll=0.0006), soft_heads={}),
        ("agent_c", "shirt"): shirt(past=0.016), ("agent_c", "trousers"): trews, ("agent_c", "jacket"): dict(suit(), set_in=dict(roll=0.0028), soft_heads=dict(radius=0.026, rounds=30)),
        ("parent", "trousers"): casual, ("parent", "top"): tee,
        ("parent", "cardigan"): dict(key="cardigan", kind="knit", thick=0.0026, smooth=2, trim=("cuff_l", "cuff_r"), set_in=dict(roll=0.0008, sink=0.0013),
                                     details=lambda g, x: f.finish_cardigan(g)),
        ("deputy", "shirt"): dict(key="shirt", kind="shirt", thick=0.0012, details=lambda g, x: f.finish_shirt(g, pockets=True)),
        ("deputy", "trousers"): dict(trews, details=lambda g, x: f.finish_trousers(g, belt="belt")),
        ("mother", "trousers"): casual, ("mother", "top"): dict(tee, kind="knit", thick=0.002),
        ("mother", "coat"): dict(key="coat", kind="coat", thick=0.0036, under=0.003, smooth=2, set_in={}, details=lambda g, x: f.finish_jacket(g, key="coat", womens=True, coat=True)),
    }


class _Lazy(dict):
    def __missing__(self, k):
        self.update(_finish())
        return dict.__getitem__(self, k)


FINISH = _Lazy()
del SUITING, POPLIN

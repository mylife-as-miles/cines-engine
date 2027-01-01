"""The postures the film needs, as things a body does: hands on a table, eyes on a phone, weight on a seat. posefit.py
finds the joint angles for each person's own skeleton and writes them into cast_spec.json.

World axes: x to the person's left, facing -y, z up. Lengths grow with the person (k). Seats and tables are the sets' own.
"""
import json
import os

import numpy as np

from posefit import HANG, Pose, Seen, arms, flat_feet, near_angle, point, pointing, unit

K = lambda sk: Seen(sk, {}).at("head")[2] / 1.612                                # noqa: E731   how big somebody is
LEG = lambda sd: [f"thigh_{sd}", f"calf_{sd}", f"foot_{sd}"]                     # noqa: E731
ARM = lambda sd: [f"clavicle_{sd}", f"upperarm_{sd}", f"lowerarm_{sd}", f"hand_{sd}"]      # noqa: E731
BACK = ["spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]


def fingers(mcp, pip, dip, thumb=(8, 11), opposition=12, spread=-8, fan=(0.72, 0.95, 1.08, 1.18), **more):
    """Fingers bent a little more from the index to the little finger, as hands at rest are."""
    d = {}
    for n, f in zip(("index", "middle", "ring", "pinky"), fan):
        d.update({f"{n}Mcp": round(mcp * f, 1), f"{n}Pip": round(pip * (0.5 + 0.5 * f), 1), f"{n}Dip": round(dip * (0.5 + 0.5 * f), 1)})
    return dict(d, thumbMcp=thumb[0], thumbIp=thumb[1], opposition=opposition, fingerSpread=spread, **more)


EASY = fingers(19, 30, 11)                                                       # hanging
LOOSE = dict(fingers(0, 0, 7, thumb=(5, 9), opposition=8), indexMcp=1, middleMcp=3, ringMcp=8, pinkyMcp=10, indexPip=14, middlePip=7, ringPip=3, pinkyPip=7)                            # hanging, nearly open
LYING = fingers(10, 17, 7, thumb=(4, 8), opposition=6, spread=0)                 # resting on something flat
HOLDS_PHONE = fingers(30, 46, 20, fan=(0.95, 1.0, 1.04, 1.1), thumb=(14, 22), opposition=30, spread=-4)
GRIPS = fingers(58, 72, 34, fan=(0.94, 1.0, 1.03, 1.06), thumb=(16, 24), opposition=40, spread=-6)      # closed round something as thick as a broomstick
BOTH_PHONE = fingers(26, 40, 18, fan=(0.9, 1.0, 1.06, 1.12), thumb=(12, 20), opposition=10, spread=-4)
AT_EAR = fingers(6, 11, 5, fan=(0.9, 1.0, 1.08, 1.2), thumb=(8, 14), opposition=26, spread=-3)      # nearly flat behind the phone
PARTS_HAIR = fingers(24, 26, 10, fan=(0.9, 1.0, 1.0, 1.0), thumb=(2, 6), opposition=8, spread=2)


def spine(z, y=0.0, x=0.0, share=(0.16, 0.20, 0.20, 0.22, 0.22)):
    """A bend shared out over the back. z: degrees back (+) or forward (-); y: to the left; x: turned to the left."""
    return {n: (x * s, y * s, z * s) for n, s in zip(BACK, share)}


def leg(z, knee, out=6, apart=-4, ankle=0):
    return lambda sd: {f"thigh_{sd}": (-out * 0.6, apart, z), f"calf_{sd}": (0, 0, knee), f"foot_{sd}": (0, 0, ankle)}


def place_of(name, k=None):
    return (lambda s: s.at(name)) if k is None else (lambda s: s.at(name)[k:k + 1])


def grip(sd):
    return lambda s: s.grip(sd)


def palm(sd):
    return lambda s: s.palm(sd)


def along(sd):
    return lambda s: s.along(sd)


def eyes_on(where, share=0.72, deg=9):
    """The head turns most of the way to what is looked at; the eyes do the rest."""
    def w(s):
        a = np.asarray(where(s) if callable(where) else where, float) - s.at("head") - 0.06 * np.array([0, 0, 1.0])
        chest = s.turn("spine_05", (0, -1, 0))
        return (s.face() - unit(share * unit(a) + (1 - share) * chest)) / np.radians(deg)
    return w


def even(*pairs):
    """Nothing in a resting body is quite the same on both sides."""
    return dict(pairs)


# ------------------------------------------------------------------------------------------------ the student
def trolley(sk):
    """On the edge of a hospital trolley, legs hanging, back rounded, head down over a phone held low in both hands above his
    left knee: the dressed left hand is then out to the side, where it can be seen past his sleeve from behind."""
    k, seat = K(sk), 0.80
    phone = np.array([0.150 * k, -0.455 * k, seat + 0.262 * k])
    st = {"pelvis": (4, 2, 12), **spine(-50, 4, 8), "neck_01": (2, 0, -9), "neck_02": (1, 0, -6), "head": (8, 1, -13),
          **leg(77, -70, 10, -13, -14)("l"), **leg(79, -84, 7, -6, -18)("r"),
          **arms("l", clavicle=(0, 2, -6), upperarm=(0, 17, -12), lowerarm=(0, 0, -44), hand=(-34, 0, 6)),
          **arms("r", clavicle=(0, 1, -10), upperarm=(10, 26, -16), lowerarm=(0, 0, -52), hand=(-34, 4, 4))}
    want = [point(grip("l"), phone + [0.047, 0.004, -0.020], 0.008), pointing(palm("l"), (-0.62, 0.20, 0.76), 14), pointing(along("l"), (-0.34, -0.90, 0.10), 14),
            point(grip("r"), phone + [-0.047, 0.006, -0.016], 0.008), pointing(palm("r"), (0.58, 0.26, 0.77), 14), pointing(along("r"), (0.52, -0.84, 0.10), 14),
            eyes_on(phone, 0.66, 14),
            lambda s: (s.at("thigh_l")[2] - s.at("calf_l")[2] - 0.012) / 0.012, lambda s: (s.at("thigh_r")[2] - s.at("calf_r")[2] - 0.004) / 0.012,
            point(place_of("lowerarm_r", 0), [-0.215 * k], 0.02), point(place_of("lowerarm_l", 0), [0.290 * k], 0.02)]
    return Pose(st, ARM("l") + ARM("r") + ["head", "neck_01", "neck_02", "thigh_l", "thigh_r"], want, dict(left=BOTH_PHONE, right=BOTH_PHONE), seat, "hang",
                trolley.__doc__, {"seat": [[-0.75, -0.13, seat - 0.10], [0.75, 0.90, seat]]}, dict(holds={"both": "phone"}, dressing="left"))


def trolley_one_hand(sk):
    """The same seat on the trolley, later: the phone in the right hand alone, the dressed left hand resting on his left thigh."""
    k, seat = K(sk), 0.80
    spec, a, s0 = first(sk, "student", "trolley")
    phone = np.array([0.020 * k, -0.425 * k, seat + 0.265 * k])
    st = {**moved(a, pelvis=(0, 1, 0), thigh_l=(-4, -4, -1), clavicle_l=(0, 1, 6), head=(-6, 1, 1)),
          **arms("l", clavicle=(0, 3, -5), upperarm=(8, 20, -14), lowerarm=(0, 0, -36), hand=(30, 0, 4))}
    thigh = lambda s, t: (1 - t) * s.at("thigh_l") + t * s.at("calf_l")      # noqa: E731
    want = [point(grip("l"), lambda s: thigh(s, 0.70) + [0.040 * k, 0, 0.096 * k], 0.006), point(place_of("calf_l", 0), [0.245 * k], 0.008), pointing(palm("l"), (-0.34, 0.06, -0.94), 9), pointing(along("l"), (0.02, -0.99, -0.06), 11),
            point(place_of("lowerarm_l", 0), [0.325 * k], 0.02), point(place_of("lowerarm_l", 1), [-0.030 * k], 0.03),
            point(grip("r"), phone + [-0.030, 0.006, -0.016], 0.010), pointing(palm("r"), (0.50, 0.36, 0.78), 14), pointing(along("r"), (0.60, -0.78, 0.16), 14),
            eyes_on(phone, 0.66, 14), point(place_of("lowerarm_r", 0), [-0.225 * k], 0.02),
            lambda s: (s.at("thigh_l")[2] - s.at("calf_l")[2] - 0.010) / 0.012, lambda s: (s.at("thigh_r")[2] - s.at("calf_r")[2] - 0.004) / 0.012]
    return Pose(st, ARM("l") + ARM("r") + ["head", "neck_01", "neck_02", "thigh_l", "thigh_r"], want, dict(left=LYING, right=HOLDS_PHONE), seat, "hang",
                trolley_one_hand.__doc__, {"seat": [[-0.75, -0.13, seat - 0.10], [0.75, 0.90, seat]]}, dict(holds={"right": "phone"}, dressing="left"))


def armchair(sk):
    """Sunk in the low easy chair before a television (student_room: cushion 0.405, wooden arms 0.585, 0.31 to each side): hips
    forward, back rounded against the cushion, forearms on the arms."""
    k, seat, arm = K(sk), 0.400, 0.585
    st = {"pelvis": (-2, 1, 20), **spine(-26, 2, -3), "neck_01": (0, 0, -8), "neck_02": (0, 0, -4), "head": (-3, 2, -3),
          **leg(66, -72, 12, -9)("l"), **leg(68, -84, 9, -8)("r"),
          **arms("l", clavicle=(0, -3, -4), upperarm=(4, 22, -12), lowerarm=(0, 0, -18), hand=(30, 0, 4)),
          **arms("r", clavicle=(0, -2, -5), upperarm=(6, 20, -14), lowerarm=(0, 0, -24), hand=(26, 0, 6))}
    want = [flat_feet((0.155 * k, -0.475 * k), (-0.135 * k, -0.415 * k), (17, 13)),
            point(grip("l"), [0.318, -0.345, arm + 0.030]), pointing(palm("l"), (-0.12, 0.0, -1), 8), pointing(along("l"), (-0.04, -0.98, -0.10), 10),
            point(grip("r"), [-0.316, -0.300, arm + 0.030]), pointing(palm("r"), (0.16, 0.0, -1), 8), pointing(along("r"), (0.06, -0.98, -0.10), 10),
            pointing(lambda s: s.face(), (-0.06, -1, -0.10), 8)]
    return Pose(st, ARM("l") + ARM("r") + LEG("l") + LEG("r") + ["head", "neck_01"], want, dict(left=LYING, right=LYING), seat, "floor", armchair.__doc__,
                {"seat": [[-0.28, -0.34, seat - 0.12], [0.28, 0.22, seat]], "arm_l": [[0.279, -0.41, arm - 0.026], [0.347, 0.22, arm]], "arm_r": [[-0.347, -0.41, arm - 0.026], [-0.279, 0.22, arm]]})


def stool(sk):
    """On a lab stool at a high bench, forearms on the bench, head down over his notes, feet on the stool's ring."""
    k, seat, top, ring = K(sk), 0.62, 0.90, 0.235
    note = np.array([0.02, -0.52 * k, top + 0.01])
    st = {"pelvis": (0, -1, -6), **spine(-36, -3, 3), "neck_01": (0, 0, -9), "neck_02": (0, 0, -6), "head": (2, -2, -10),
          **leg(80, -88, 9, -8)("l"), **leg(74, -92, 7, -6)("r"),
          **arms("l", clavicle=(0, -3, -9), upperarm=(4, 18, -32), lowerarm=(0, 0, -42), hand=(40, 0, 0)),
          **arms("r", clavicle=(0, -3, -10), upperarm=(4, 20, -30), lowerarm=(0, 0, -40), hand=(36, 0, 0))}
    want = [point(grip("l"), [0.135 * k, -0.46 * k, top + 0.030]), pointing(palm("l"), (-0.10, 0.05, -1), 7), pointing(along("l"), (-0.62, -0.78, 0), 9),
            point(grip("r"), [-0.140 * k, -0.49 * k, top + 0.034]), pointing(palm("r"), (0.35, 0.05, -1), 8), pointing(along("r"), (0.46, -0.88, 0), 9),
            point(place_of("lowerarm_l"), [0.285 * k, -0.235 * k, top + 0.050], 0.012), point(place_of("lowerarm_r"), [-0.295 * k, -0.255 * k, top + 0.050], 0.012),
            eyes_on(note),
            # feet on the ring, heels hanging behind it
            point(place_of("foot_l"), [0.115, -0.265, ring + 0.105], 0.015), point(place_of("foot_r"), [-0.110, -0.235, ring + 0.100], 0.015)]
    return Pose(st, ARM("l") + ARM("r") + LEG("l") + LEG("r") + BACK + ["head", "neck_01"], want, dict(left=LYING, right=fingers(26, 34, 14, thumb=(12, 18), opposition=26)), seat, "ring",
                stool.__doc__, {"seat": [[-0.17, -0.20, seat - 0.05], [0.17, 0.14, seat]], "desk": [[-0.9, -1.0, top - 0.04], [0.9, -0.20 * k, top]]})


# ------------------------------------------------------------------------------------------------ on their feet
def standing(sk, weight="r", free=(0.150, -0.060), own=(0.024, 0.018), out=(7, 14), soft=-17, lean=0.0, tilt=3.5):
    """Weight on one leg: that hip higher, the other knee soft, the shoulders falling the other way. free, own: where the two
    ankles are, out to their own side and back, in metres for somebody of 1.75 m. Returns start, free joints and wishes."""
    k, m = K(sk), 1 if weight == "l" else -1                       # everything below is for the weight on the left, mirrored for the right
    o = "r" if weight == "l" else "l"
    st = {"pelvis": (-m * 2, -m * tilt, lean * 0.4), **spine(lean * 0.6, m * (tilt + 1.5), m * 2), "neck_01": (0, m * 1, 0),
          f"thigh_{weight}": (-3, 3, 3), f"calf_{weight}": (0, 0, -4), f"thigh_{o}": (-5, -4, 13), f"calf_{o}": (0, 0, soft)}
    a, b = (m * own[0] * k, own[1] * k), (-m * free[0] * k, free[1] * k)
    want = [flat_feet(a, b, out) if weight == "l" else flat_feet(b, a, out[::-1]), near_angle(f"calf_{weight}", 2, -4, 2), near_angle(f"calf_{o}", 2, soft, 4)]
    return k, st, LEG("l") + LEG("r"), want


def hanging(sd, turn=-7, elbow=19, back=7, y=29):
    """An arm at rest beside the body."""
    return arms(sd, upperarm=(-6, y, back), lowerarm=(0, 0, elbow), hand=(turn, 0, -4))


def at_rest(sk, y=27):
    """Standing and waiting, arms hanging. y: how near the body (a thick coat holds them off it: 20)."""
    k, st, f, want = standing(sk, "r")
    st.update({**hanging("l", -7, 17, 7, y), **hanging("r", -9, 23, 5, y), "head": (5, 1, -5)})
    return Pose(st, f, want, dict(left=EASY, right=fingers(22, 33, 12)), note=at_rest.__doc__)


def about_to_go(sk):
    """Standing with the coat on, about to leave: elbows easily bent, the right hand before the hip, the left one lower;
    the head turned to the door, a little to her left."""
    k, st, f, want = standing(sk, "r")
    st.update({**arms("l", upperarm=(-6, 23, 10), lowerarm=(0, 0, 6), hand=(-8, 0, -4)),
               **arms("r", upperarm=(-5, 24, 13), lowerarm=(0, 0, -9), hand=(-10, 0, -2)), "neck_01": (3, -1, 0), "head": (13, 5, -5)})
    return Pose(st, f, want, dict(left=EASY, right=fingers(26, 36, 14)), note=about_to_go.__doc__)


def worktop_lean(sk, edge=0.345, top=0.905):
    """At a kitchen window at night, both hands on the edge of the worktop, looking out."""
    k, st, f, want = standing(sk, "l", lean=-9)
    st.update({**arms("l", clavicle=(0, -7, -4), upperarm=(-4, 18, -12), lowerarm=(0, 0, 26), hand=(22, 0, -46)),
               **arms("r", clavicle=(0, -5, -5), upperarm=(-4, 16, -16), lowerarm=(0, 0, 22), hand=(20, 0, -44)), "neck_01": (0, 0, 4), "head": (6, 0, 2)})
    want += [point(grip("l"), [0.235 * k, -edge - 0.050, top + 0.030]), pointing(palm("l"), (-0.05, 0.10, -1), 9), pointing(along("l"), (-0.10, -0.97, -0.10), 12),
             point(grip("r"), [-0.255 * k, -edge - 0.046, top + 0.030]), pointing(palm("r"), (0.05, 0.10, -1), 9), pointing(along("r"), (0.18, -0.96, -0.10), 12)]
    # the hands lie flat: measured on the skin against the board at `top`; the fit above sets the arms, then hand_l [37.01, 19.21, -21.59] and hand_r [31.74, 20.49, -23.63]
    return Pose(st, f + ARM("l") + ARM("r"), want, {"left": {"indexMcp": -45.8, "indexPip": -1.4, "indexDip": 2.0, "middleMcp": -40.4, "middlePip": -11.4, "middleDip": 2.0, "ringMcp": -41.1, "ringPip": -12.4, "ringDip": 2.0, "pinkyMcp": -50.1, "pinkyPip": -1.0, "pinkyDip": 2.0, "thumbMcp": 2, "thumbIp": 6, "opposition": 0, "fingerSpread": 16, "thumbSpread": -35.9, "thumbBase": 15.2, "thumbRoll": 4.5}, "right": {"indexMcp": -45.9, "indexPip": -1.5, "indexDip": 2.0, "middleMcp": -40.7, "middlePip": -11.5, "middleDip": 2.0, "ringMcp": -41.8, "ringPip": -12.3, "ringDip": 2.0, "pinkyMcp": -50.8, "pinkyPip": -1.0, "pinkyDip": 2.0, "thumbMcp": 2, "thumbIp": 6, "opposition": 0, "fingerSpread": 16, "thumbSpread": -35.6, "thumbBase": 17.0, "thumbRoll": 4.7}},
                note=worktop_lean.__doc__)


def worktop_cup(sk, edge=0.365, top=0.905):
    """At a kitchen window at dusk: the left hand on the worktop, a cup in the right held before her, the head turned a little
    to the street."""
    k, st, f, want = standing(sk, "r", free=(0.150, -0.050))
    st.update({**arms("l", clavicle=(0, 0, -2), upperarm=(-4, 20, -10), lowerarm=(0, 0, 14), hand=(20, 0, -36)),
               **arms("r", clavicle=(0, 1, -5), upperarm=(4, 24, -8), lowerarm=(0, 0, -68), hand=(-18, 0, 6)), "head": (12, 2, -3)})
    want += [point(grip("l"), [0.215 * k, -edge - 0.045, top + 0.030]), pointing(palm("l"), (-0.05, 0.10, -1), 9), pointing(along("l"), (-0.18, -0.95, -0.12), 12),
             point(grip("r"), [-0.045 * k, -0.265 * k, 1.155 * k], 0.02), pointing(palm("r"), (0.80, 0.50, 0.10), 16), pointing(along("r"), (0.70, -0.62, 0.25), 16)]
    return Pose(st, f + ARM("l") + ARM("r"), want, dict(left=fingers(7, 13, 6, thumb=(2, 6), opposition=0, spread=8), right=fingers(36, 42, 18, fan=(0.95, 1, 1.03, 1.06), thumb=(8, 10), opposition=30)),
                note=worktop_cup.__doc__)


def hair_out(sk):
    """Coat on: both hands under the hair at the nape, lifting it out over the scarf; elbows up and out, the head a little down."""
    k, st, f, want = standing(sk, "l", free=(0.150, -0.045))
    up = dict(clavicle=(0, -20, 4), upperarm=(-30, -62, -18), lowerarm=(0, 0, -92), hand=(10, 0, 8))
    st.update({**arms("l", **up), **arms("r", **up), "neck_01": (0, 0, -5), "neck_02": (0, 0, -4), "head": (-5, 2, -6)})
    nape = lambda s: (s.at("neck_02") + s.at("head")) / 2                        # noqa: E731
    want += [point(grip("l"), lambda s: nape(s) + [0.062 * k, 0.088 * k, -0.010], 0.008), point(grip("r"), lambda s: nape(s) + [-0.058 * k, 0.092 * k, 0.012], 0.008),
             pointing(palm("l"), (-0.40, -0.90, 0.05), 14), pointing(palm("r"), (0.36, -0.92, 0.05), 14),
             pointing(along("l"), (-0.86, 0.34, 0.30), 16), pointing(along("r"), (0.84, 0.36, 0.36), 16),
             point(place_of("lowerarm_l", 2), lambda s: [s.at("upperarm_l")[2] + 0.030], 0.03), point(place_of("lowerarm_r", 2), lambda s: [s.at("upperarm_r")[2] + 0.055], 0.03)]
    return Pose(st, f + ARM("l") + ARM("r"), want, dict(left=PARTS_HAIR, right=PARTS_HAIR), note=hair_out.__doc__)


def phone_ear(sk, sd="r", other="hang", bow=-8, weight="l"):
    """On the phone: it lies at the ear, the elbow hangs out; the other arm hangs, or crosses over and holds the elbow."""
    k, st, f, want = standing(sk, weight)
    m, o = (1 if sd == "l" else -1), "r" if sd == "l" else "l"
    st.update({**arms(sd, clavicle=(0, -6, -2), upperarm=(-20, 12, -22), lowerarm=(0, 0, -98), hand=(-10, 0, 6)), "neck_01": (0, -m * 2, bow * 0.3), "head": (m * 5, -m * 4, bow)})
    ear = lambda s: s.at("head") + s.turn("head", (m * 0.078 * k, -0.010, 0.045 * k))      # noqa: E731
    want += [point(grip(sd), lambda s: ear(s) + [m * 0.034, -0.028, -0.030], 0.008), pointing(palm(sd), lambda s: s.turn("head", (-m * 0.95, 0.10, 0.12)), 12),
             pointing(along(sd), (-m * 0.10, -0.28, 0.95), 16), point(place_of(f"lowerarm_{sd}", 0), lambda s: [m * 0.300 * k], 0.03)]
    free = f + ARM(sd)
    digits = {"left" if sd == "l" else "right": AT_EAR, "right" if sd == "l" else "left": EASY}
    if other == "elbow":
        st.update(arms(o, clavicle=(0, 1, -7), upperarm=(14, 22, -14), lowerarm=(0, 0, -62), hand=(10, 0, 8)))
        want += [point(grip(o), lambda s: 0.25 * s.at(f"upperarm_{sd}") + 0.75 * s.at(f"lowerarm_{sd}") + [-m * 0.030, -0.062, -0.010], 0.01),
                 pointing(palm(o), (m * 0.35, 0.90, 0.05), 16), pointing(along(o), (m * 0.94, -0.05, 0.20), 16)]
        free += ARM(o)
        digits["right" if sd == "l" else "left"] = fingers(30, 34, 14, thumb=(6, 10), opposition=20)
    else:
        st.update(hanging(o))
    return Pose(st, free, want, digits, note=phone_ear.__doc__, more=dict(holds={"left" if sd == "l" else "right": "phone at the ear"}))


def phone_read(sk, sd="r", high=1.20, ahead=0.34, weight="l"):
    """Standing outside, the head down over a phone held low before the chest."""
    k, st, f, want = standing(sk, weight, free=(0.150, -0.030))
    m, o = (1 if sd == "l" else -1), "r" if sd == "l" else "l"
    at = np.array([m * 0.085 * k, -ahead * k, high * k])
    st.update({**arms(sd, clavicle=(0, 1, -6), upperarm=(4, 24, -8), lowerarm=(0, 0, -64), hand=(-38, 4, 4)), **hanging(o), "neck_01": (0, 0, -9), "neck_02": (0, 0, -6), "head": (m * 3, 0, -14)})
    want += [point(grip(sd), at, 0.015), pointing(palm(sd), (-m * 0.62, 0.45, 0.64), 14), pointing(along(sd), (-m * 0.60, -0.74, 0.28), 14), eyes_on(at, 0.62, 14),
             point(place_of(f"lowerarm_{sd}", 0), [m * 0.285 * k], 0.02)]
    return Pose(st, f + ARM(sd) + ["head", "neck_01", "neck_02"], want, {"left" if sd == "l" else "right": HOLDS_PHONE, "right" if sd == "l" else "left": EASY},
                note=phone_read.__doc__, more=dict(holds={"left" if sd == "l" else "right": "phone"}))


def at_table(sk, seat=0.455, top=0.742):
    """On a chair drawn to the long side of a table, seen from behind: forearms on the table, the head down."""
    k = K(sk)
    st = {"pelvis": (1, 1, -2), **spine(-26, 2, 3), "neck_01": (0, 0, -6), "neck_02": (0, 0, -4), "head": (4, 1, -6),
          **leg(80, -84, 8, -6)("l"), **leg(80, -92, 8, -6)("r"),
          **arms("l", clavicle=(0, 0, -7), upperarm=(6, 24, -26), lowerarm=(0, 0, -44), hand=(38, 0, 0)),
          **arms("r", clavicle=(0, 0, -8), upperarm=(6, 24, -26), lowerarm=(0, 0, -46), hand=(38, 0, 0))}
    want = [flat_feet((0.130 * k, -0.400 * k), (-0.120 * k, -0.320 * k), (10, 12)),
            point(grip("l"), [0.060 * k, -0.400 * k, top + 0.034]), pointing(palm("l"), (-0.15, 0.10, -1), 10), pointing(along("l"), (-0.86, -0.50, 0), 14),
            point(grip("r"), [-0.090 * k, -0.430 * k, top + 0.034]), pointing(palm("r"), (0.15, 0.10, -1), 10), pointing(along("r"), (0.80, -0.60, 0), 14),
            point(place_of("lowerarm_l"), [0.300 * k, -0.260 * k, top + 0.055], 0.02), point(place_of("lowerarm_r"), [-0.310 * k, -0.270 * k, top + 0.055], 0.02)]
    return Pose(st, ARM("l") + ARM("r") + LEG("l") + LEG("r") + BACK + ["head", "neck_01"], want, dict(left=LYING, right=LYING), seat, "floor", at_table.__doc__,
                {"seat": [[-0.20, -0.22, seat - 0.04], [0.20, 0.20, seat]], "table": [[-0.60, -1.00, top - 0.03], [0.60, -0.235 * k, top]]})


def frozen(sk):
    """At the foot of the stairs, stopped: weight on both feet, arms hanging, the face lifted up the stairs."""
    k, st, f, want = standing(sk, "l", free=(0.125, 0.010), own=(0.070, -0.015), soft=-7, tilt=1.0)
    st.update({**hanging("l", -12, 14, 4), **hanging("r", -8, 11, 7), "neck_01": (0, 0, 4), "head": (-3, 0, 7)})
    return Pose(st, f, want, dict(left=fingers(16, 24, 9), right=fingers(25, 36, 13)), note=frozen.__doc__)


def belt_hand(sk):
    """An officer waiting at a door: one hand on the front of the belt, the other hanging."""
    k, st, f, want = standing(sk, "l", free=(0.165, -0.030), soft=-10, tilt=2)
    st.update({**hanging("r", -8, 15, 6), **arms("l", clavicle=(0, 1, -5), upperarm=(8, 20, 10), lowerarm=(0, 0, -50), hand=(14, 0, 10)), "head": (-8, 0, 2)})
    want += [point(grip("l"), lambda s: s.at("spine_01") + [0.075 * k, -0.165 * k, 0.0], 0.012), pointing(palm("l"), (-0.15, 0.98, 0.05), 14), pointing(along("l"), (-0.90, -0.15, -0.35), 14)]
    return Pose(st, f + ARM("l"), want, dict(left=fingers(26, 32, 12), right=EASY), note=belt_hand.__doc__)


def looks_in(sk):
    """An officer stopped beside a parked car, bent a little to see in through its window on the left."""
    k, st, f, want = standing(sk, "r", free=(0.175, -0.120), lean=-17, soft=-20)
    st.update({**hanging("l", -10, 8, -6), **hanging("r", -8, 6, -2), "neck_01": (6, 2, -2), "neck_02": (5, 1, 0), "head": (22, 5, -2)})
    return Pose(st, f, want, dict(left=EASY, right=fingers(24, 34, 12)), note=looks_in.__doc__)


def draws_curtain(sk):
    """A nurse at the free edge of a curtain she has just drawn: the right hand is closed on it, 1.40 m high, 0.38 m before her
    and 0.31 m to her right; the other arm hangs."""
    k, st, f, want = standing(sk, "l", free=(0.165, -0.075), soft=-14)
    st.update({**arms("r", clavicle=(0, -8, -9), upperarm=(-26, -4, -36), lowerarm=(0, 0, -48), hand=(-6, 0, 2)), **hanging("l", -8, 13, 8, 19), "upperarm_l": (-14, 19, 8), "hand_l": (0, 0, 12), "head": (-9, 1, 2)})      # the arm hangs clear of a wide straight top
    want += [point(grip("r"), [-0.31, -0.38, 1.40], 0.010), pointing(palm("r"), (0.92, 0.25, 0.0), 16), pointing(along("r"), (0.02, -0.76, 0.64), 18)]
    return Pose(st, f + ARM("r"), want, dict(left=LOOSE, right=fingers(48, 62, 28, fan=(0.95, 1, 1.03, 1.06), thumb=(10, 18), opposition=46)), note=draws_curtain.__doc__)


def torch_low(sk):
    """An officer on a landing, waiting before a shut door: a torch in the right hand, low beside the thigh, its light on the
    boards ahead."""
    k, st, f, want = standing(sk, "l", free=(0.160, -0.040), soft=-11, tilt=2)
    st.update({**hanging("l", -7, 16, 7), **arms("r", upperarm=(-7, 25, 9), lowerarm=(0, 0, 10), hand=(0, -14, 0)), "neck_01": (0, 0, -2), "head": (-4, 1, -6)})
    return Pose(st, f, want, dict(left=EASY, right=GRIPS), note=torch_low.__doc__, more=dict(holds={"right": "torch"}))


def walking(sk):
    """Walking away: the right heel has just come down, the left foot is leaving, the arms swing against the legs."""
    k = K(sk)
    st = {"pelvis": (-5, 1, -2), **spine(-2, -1, 9), "neck_01": (-2, 0, -3), "head": (-3, 0, -6), "thigh_r": (-4, 2, 24), "calf_r": (0, 0, -7), "foot_r": (0, 0, 6),
          "thigh_l": (-4, 3, -14), "calf_l": (0, 0, -22), "foot_l": (0, 0, -18), "ball_l": (0, 0, 22), **hanging("l", -8, 8, -20), **hanging("r", -8, 16, 20)}

    def w(s):
        r, l, h = s.at("foot_r"), s.at("foot_l"), s.at("ball_l")
        return np.r_[(r[:2] - np.array([-0.050, -0.330]) * k) / 0.008, (h[:2] - np.array([0.055, 0.235]) * k) / 0.008, (h[2] - s.sk.shoe - 0.022) / 0.004, (l[2] - s.sk.shoe - 0.155 * k) / 0.006,
                     (r[2] - s.sk.shoe - 0.088 * k) / 0.004]
    return Pose(st, LEG("l") + LEG("r") + ["ball_l"], [w], dict(left=EASY, right=EASY), note=walking.__doc__)


# ------------------------------------------------------------------------------------------------ at her table
def reaches(sk, seat=0.455, top=0.742, edge=0.180, phone=(-0.100, -0.565)):
    """At the kitchen table, her right hand laid on a dark phone, the left forearm along the edge, the head bent to it."""
    k = K(sk)
    st = {"pelvis": (-2, -1, -4), **spine(-22, -2, -3), "neck_01": (0, 0, -7), "neck_02": (0, 0, -5), "head": (-7, -2, -8),
          **leg(80, -82, 5, -3)("l"), **leg(80, -92, 5, -3)("r"),
          **arms("l", clavicle=(0, 0, -7), upperarm=(6, 24, -24), lowerarm=(0, 0, -44), hand=(38, 0, 0)),
          **arms("r", clavicle=(0, 0, -12), upperarm=(2, 24, -40), lowerarm=(0, 0, -14), hand=(34, 0, -6))}
    spot = np.array([phone[0], phone[1], top + 0.016])
    want = [flat_feet((0.095 * k, -0.400 * k), (-0.085 * k, -0.330 * k), (7, 9)),
            point(grip("r"), spot + [0, 0.012, 0.030]), pointing(palm("r"), (0.02, 0.06, -1), 7), pointing(along("r"), (0.16, -0.98, -0.02), 10),
            point(grip("l"), [0.055 * k, -edge - 0.095, top + 0.034]), pointing(palm("l"), (-0.18, 0.10, -1), 9), pointing(along("l"), (-0.93, -0.36, 0), 12),
            point(place_of("lowerarm_l"), [0.285 * k, -edge - 0.030, top + 0.055], 0.015), eyes_on(spot, 0.60, 12)]
    return Pose(st, ARM("l") + ARM("r") + LEG("l") + LEG("r") + BACK + ["head", "neck_01"], want, dict(left=LYING, right=fingers(8, 16, 7, thumb=(3, 8), opposition=6, spread=4)), seat, "floor",
                reaches.__doc__, {"seat": [[-0.19, -0.24, seat - 0.04], [0.19, 0.19, seat]], "table": [[-0.60, -1.20, top - 0.03], [0.60, -edge, top]]})


# ------------------------------------------------------------------------------------------------ second states
# Small movements for the film: every one starts from the fitted first state and ends here; second.py moves the finished
# clothes, the hair and the skin from one to the other. "shift": how far the whole figure goes in the room.
def first(sk, cid, pose):
    """The first state as it was fitted: its angles, its hands and fingers, and the body in it."""
    spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast_spec.json")))["characters"][cid]["poses"][pose]
    a = {n: np.array(v, float) for n, v in spec["angles"].items()}
    return spec, a, Seen(sk, a, spec["pelvis"] if spec.get("feet_off") else True)


def moved(a, **by):
    return {**{n: tuple(v) for n, v in a.items()}, **{n: tuple(np.array(a.get(n, (0, 0, 0)), float) + v) for n, v in by.items()}}


def hands_stay(s0, sides="lr", up=0.0, tol=0.002):
    """Both hands where they were, turned as they were."""
    w = []
    for sd in sides:
        w += [point(grip(sd), s0.grip(sd) + [0, 0, up], tol), pointing(palm(sd), s0.palm(sd), 3), pointing(along(sd), s0.along(sd), 3)]
    return w


def breathes(sk, pose="trolley"):
    """Breathing in on the trolley: chest and shoulders rise by some 7 mm, the head sinks by 8 degrees; the phone stays."""
    spec, a, s0 = first(sk, "student", pose)
    st = moved(a, spine_03=(0, 0, 0.4), spine_04=(0, 0, 0.7), spine_05=(0, 0, 0.9), clavicle_l=(0, -2.2, 0), clavicle_r=(0, -2.2, 0), neck_01=(0, 0, -2.5), neck_02=(0, 0, -2.5), head=(0, 0, -5.0))
    return Pose(st, [f"{b}_{sd}" for b in ("upperarm", "lowerarm", "hand") for sd in "lr"], hands_stay(s0), spec["digits"], 0.80, "hang", breathes.__doc__, spec["props"],
                {k: spec[k] for k in ("holds", "dressing") if k in spec})


def leans_in(sk):
    """In the easy chair, leaning forward a little toward the screen; the hands stay on the chair's arms."""
    spec, a, s0 = first(sk, "student", "armchair")
    st = moved(a, pelvis=(0, 0, -2), spine_01=(0, 0, -1.6), spine_02=(0, 0, -2.0), spine_03=(0, 0, -1.8), spine_04=(0, 0, -1.6), spine_05=(0, 0, -1.2), neck_01=(0, 0, 1.5), head=(0, 0, 3.0))
    lg = [point(place_of(f"foot_{sd}"), s0.at(f"foot_{sd}"), 0.002) for sd in "lr"]
    return Pose(st, [f"{b}_{sd}" for b in ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot") for sd in "lr"], hands_stay(s0, tol=0.003) + lg, spec["digits"], 0.400, "floor", leans_in.__doc__, spec["props"])


def lab_breath(sk):
    """Breathing over his notes: the back rises a little, the hands stay on the bench."""
    spec, a, s0 = first(sk, "student", "stool")
    st = moved(a, spine_03=(0, 0, 0.5), spine_04=(0, 0, 0.7), spine_05=(0, 0, 0.8), clavicle_l=(0, -1.8, 0), clavicle_r=(0, -1.8, 0), head=(0, 0, -2.0))
    return Pose(st, [f"{b}_{sd}" for b in ("upperarm", "lowerarm", "hand") for sd in "lr"], hands_stay(s0), spec["digits"], 0.62, "ring", lab_breath.__doc__, spec["props"])


def other_foot(sk, cid="student"):
    """Standing still: a breath, and a little of the weight goes to the other foot."""
    spec, a, s0 = first(sk, cid, "stand")
    go = np.array([0.028, -0.006, 0.0])
    st = moved(a, pelvis=(1, 2.2, 0), spine_02=(0, -1.0, 0), spine_04=(0, -0.9, 0.5), spine_05=(0, 0, 0.6), clavicle_l=(0, -1.5, 0), clavicle_r=(0, -1.5, 0), head=(4, 0, -2))
    want = []
    for sd in "lr":
        want += [point(place_of(f"foot_{sd}"), lambda s, sd=sd: np.r_[s0.at(f"foot_{sd}")[:2] - go[:2], s.at(f"foot_{sd}")[2]], 0.002), pointing(lambda s, sd=sd: s.turn(f"foot_{sd}", (0, -1, 0)), s0.turn(f"foot_{sd}", (0, -1, 0)), 1.5),
                 pointing(lambda s, sd=sd: s.turn(f"foot_{sd}", (0, 0, 1)), s0.turn(f"foot_{sd}", (0, 0, 1)), 1.5)]
    want += [lambda s: (s.at("foot_l")[2] - s.at("foot_r")[2] - s0.at("foot_l")[2] + s0.at("foot_r")[2]) / 0.002]
    return Pose(st, LEG("l") + LEG("r"), want, spec["digits"], note=other_foot.__doc__, more=dict(shift=go.tolist(), **({"holds": spec["holds"]} if "holds" in spec else {})))


def other_step(sk):
    """The opposite step of walking: every angle of the left side on the right, and the other way round."""
    spec, a, s0 = first(sk, "student", "walk")
    flip = lambda n: n[:-1] + {"l": "r", "r": "l"}[n[-1]] if n[-2:] in ("_l", "_r") else n       # noqa: E731
    st = {flip(n): (v if n[-2:] in ("_l", "_r") else v * [-1, -1, 1]) for n, v in a.items()}
    return Pose({n: tuple(v) for n, v in st.items()}, [], [], spec["digits"], note=other_step.__doc__)


def steps_off(sk):
    """At the door, about to go: the weight comes on to the front foot, the head turns a little more to the door."""
    spec, a, s0 = first(sk, "maria", "door")
    go = np.array([0.045, -0.038, 0.0])
    st = moved(a, pelvis=(1.5, 2.5, -1.5), spine_02=(0.5, -1.2, 0), spine_04=(0.5, -1.0, 0), neck_01=(2, 0, 0), head=(7, -1, 0), thigh_l=(0, 0, -6), calf_l=(0, 0, 9), upperarm_l=(0, 0, -2), upperarm_r=(0, 0, 3))
    want = []
    for sd in "lr":
        want += [point(place_of(f"foot_{sd}"), lambda s, sd=sd: np.r_[s0.at(f"foot_{sd}")[:2] - go[:2], s.at(f"foot_{sd}")[2]], 0.002), pointing(lambda s, sd=sd: s.turn(f"foot_{sd}", (0, -1, 0)), s0.turn(f"foot_{sd}", (0, -1, 0)), 1.5),
                 pointing(lambda s, sd=sd: s.turn(f"foot_{sd}", (0, 0, 1)), s0.turn(f"foot_{sd}", (0, 0, 1)), 1.5)]
    want += [lambda s: (s.at("foot_l")[2] - s.at("foot_r")[2] - s0.at("foot_l")[2] + s0.at("foot_r")[2]) / 0.002]
    return Pose(st, LEG("l") + LEG("r"), want, spec["digits"], note=steps_off.__doc__, more=dict(shift=go.tolist()))


def torch_swings(sk):
    """The torch arm swings forward by some 25 degrees: the light goes from the boards to the door."""
    spec, a, s0 = first(sk, "officer_a", "stand")
    return Pose(moved(a, upperarm_r=(0, 0, -15), lowerarm_r=(0, 0, -10), clavicle_r=(0, 0, -1), head=(-3, 0, 3)), [], [], spec["digits"], note=torch_swings.__doc__, more={"holds": spec["holds"]})


def phone_down(sk):
    """The moment before: the phone still a hand's breadth and a half from the ear. Play it from here to the first state."""
    spec, a, s0 = first(sk, "friend", "phone")
    return Pose(moved(a, lowerarm_r=(0, 0, 24), upperarm_r=(0, 2, -4), head=(-2, 1, 2)), [], [], spec["digits"], note=phone_down.__doc__, more={"holds": spec["holds"]})


def steps_past(sk):
    """One step past the curtain: the body goes 0.26 m forward over the left foot, the right foot comes through, the hand lets go."""
    spec, a, s0 = first(sk, "nurse", "curtain")
    go = np.array([-0.020, -0.260, 0.0])
    l, rr = s0.at("foot_l")[:2] - go[:2], s0.at("foot_r")[:2] - go[:2] + [0, -0.50]
    st = moved(a, pelvis=(-3, 0, -2), spine_03=(3, 0, 0), spine_05=(3, 0, 0), thigh_l=(0, 0, -16), calf_l=(0, 0, 0), thigh_r=(0, 0, 14), calf_r=(0, 0, 4), head=(5, 0, 0),
               upperarm_r=(8, 18, 6), lowerarm_r=(0, 0, 6), upperarm_l=(0, 0, -9))
    want = [point(lambda s: s.at("foot_l")[:2], l, 0.006), point(lambda s: s.at("foot_r")[:2], rr, 0.006), point(lambda s: s.at("foot_r")[2:3], s0.at("foot_r")[2:3], 0.006)]
    return Pose(st, ["thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r"], want, spec["digits"], note=steps_past.__doc__, more=dict(shift=go.tolist()))


OF = {"maria": {"rest": lambda sk: at_rest(sk, 20), "door": about_to_go, "hall": hair_out, "window": worktop_cup, "table": reaches, "door_b": steps_off},
      "student": {"trolley": trolley, "armchair": armchair, "stool": stool, "stand": at_rest, "walk": walking, "trolley_b": breathes, "trolley2": trolley_one_hand, "trolley2_b": lambda sk: breathes(sk, "trolley2"), "armchair_b": leans_in, "stool_b": lab_breath, "stand_b": other_foot, "walk_b": other_step},
      "partner": {"window": worktop_lean, "phone": phone_ear, "table": at_table},
      "friend": {"phone": lambda sk: phone_ear(sk, "r", "elbow", weight="r"), "phone_b": phone_down},
      "guest": {"stairs": frozen, "step": phone_read},
      "officer_a": {"stand": torch_low, "car": looks_in, "stand_b": lambda sk: other_foot(sk, "officer_a")}, "officer_b": {"stand": belt_hand, "stand_b": lambda sk: other_foot(sk, "officer_b")},
      "nurse": {"curtain": draws_curtain, "curtain_b": steps_past}}
OF = {who: {n: f for n, f in of.items() if f} for who, of in OF.items()}
__all__ = ["OF", "HANG"]

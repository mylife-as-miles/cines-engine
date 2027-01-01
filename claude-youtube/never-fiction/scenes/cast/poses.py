"""The postures the film needs, as things a body does: hands on a table, eyes on a phone, weight on a seat. posefit.py
finds the joint angles for each person's own skeleton and writes them into cast_spec.json.

World axes: x to the person's left, facing -y, z up. Lengths grow with the person (k). Seats and tables are the sets' own.
"""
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
LYING = fingers(10, 17, 7, thumb=(4, 8), opposition=6, spread=0)                 # resting on something flat
HOLDS_PHONE = fingers(30, 46, 20, fan=(0.95, 1.0, 1.04, 1.1), thumb=(14, 22), opposition=30, spread=-4)
AT_EAR = fingers(34, 44, 18, fan=(0.9, 1.0, 1.04, 1.1), thumb=(10, 16), opposition=34, spread=-2)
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
    """On the edge of a hospital trolley, legs hanging, back rounded over a phone in his right hand. The left forearm rests
    along his thigh, the dressed hand palm up by the knee, out to the side where it can be seen from behind."""
    k, seat = K(sk), 0.80
    phone = np.array([-0.040 * k, -0.405 * k, seat + 0.330 * k])
    st = {"pelvis": (4, 2, 12), **spine(-50, 4, 5), "neck_01": (1, 0, -9), "neck_02": (1, 0, -6), "head": (5, 1, -12),
          **leg(77, -70, 10, -13, -14)("l"), **leg(79, -84, 7, -6, -18)("r"),
          **arms("l", clavicle=(0, 2, -6), upperarm=(0, 15, -8), lowerarm=(0, 0, -38), hand=(-40, 0, 8)),
          **arms("r", clavicle=(0, 1, -7), upperarm=(2, 22, -10), lowerarm=(0, 0, -62), hand=(-40, 4, 4))}
    thigh = lambda s: s.at("thigh_l") + 0.80 * (s.at("calf_l") - s.at("thigh_l"))          # noqa: E731
    want = [point(grip("r"), phone, 0.015), pointing(palm("r"), (0.66, 0.42, 0.62), 14), pointing(along("r"), (0.62, -0.73, 0.28), 14),
            point(grip("l"), lambda s: thigh(s) + [0.035, 0.0, 0.116], 0.010), pointing(palm("l"), (-0.45, 0.0, 0.90), 14),
            pointing(along("l"), (0.04, -0.99, -0.06), 12), eyes_on(phone, 0.66, 14),
            lambda s: (s.at("thigh_l")[2] - s.at("calf_l")[2] - 0.012) / 0.012, lambda s: (s.at("thigh_r")[2] - s.at("calf_r")[2] - 0.004) / 0.012,
            point(place_of("lowerarm_r", 0), [-0.275 * k], 0.02), point(place_of("lowerarm_l", 0), [0.300 * k], 0.02)]
    return Pose(st, ARM("l") + ARM("r") + ["head", "neck_01", "neck_02", "thigh_l", "thigh_r"], want, dict(left=fingers(22, 34, 14, thumb=(4, 8)), right=HOLDS_PHONE), seat, "hang",
                trolley.__doc__, {"seat": [[-0.75, -0.13, seat - 0.10], [0.75, 0.90, seat]]}, dict(holds={"right": "phone"}, dressing="left"))


def armchair(sk):
    """Sunk in an armchair before a television: hips forward, back rounded against the cushion, forearms on the arms."""
    k, seat = K(sk), 0.43
    st = {"pelvis": (-2, 1, 20), **spine(-26, 2, -3), "neck_01": (0, 0, -8), "neck_02": (0, 0, -4), "head": (-3, 2, -3),
          **leg(66, -72, 12, -9)("l"), **leg(68, -84, 9, -8)("r"),
          **arms("l", clavicle=(0, -3, -4), upperarm=(4, 22, -12), lowerarm=(0, 0, -18), hand=(30, 0, 4)),
          **arms("r", clavicle=(0, -2, -5), upperarm=(6, 20, -14), lowerarm=(0, 0, -24), hand=(26, 0, 6))}
    want = [flat_feet((0.155 * k, -0.475 * k), (-0.135 * k, -0.415 * k), (17, 13)),
            point(grip("l"), [0.335 * k, -0.345 * k, seat + 0.205]), pointing(palm("l"), (-0.12, 0.0, -1), 8), pointing(along("l"), (-0.10, -0.98, -0.12), 10),
            point(grip("r"), [-0.330 * k, -0.300 * k, seat + 0.205]), pointing(palm("r"), (0.16, 0.0, -1), 8), pointing(along("r"), (0.12, -0.98, -0.12), 10),
            pointing(lambda s: s.face(), (-0.06, -1, -0.10), 8)]
    return Pose(st, ARM("l") + ARM("r") + LEG("l") + LEG("r") + ["head", "neck_01"], want, dict(left=LYING, right=LYING), seat, "floor", armchair.__doc__,
                {"seat": [[-0.28, -0.40, seat - 0.12], [0.28, 0.26, seat]]})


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


OF = {"student": {"trolley": trolley, "armchair": armchair, "stool": stool}}
__all__ = ["OF", "HANG"]

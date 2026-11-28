"""Shared clock and paths of the animated key beats B5-B7 (scenes/anim_beats/).

The calibration shots' helpers (scenes/anim_tests/common.py: stage builder, per-frame baking, moving camera, the film's
render settings, save) are reused as they are; only the clock differs. A new beat runs a 4.5 s body (108 frames at
24 fps) plus a 10-frame handle at each end: frames 1-128, the cut uses 11-118. common's functions read F0, F1 and
FRAMES as module globals at call time, so set_clock() rewrites them there.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SCENES, "anim_tests"))
import common as C  # noqa: E402  (puts noir-kit, scenes and scenes/stages on the path, imports bpy)

OUT = os.path.join(C.PROD, "out", "anim_beats")
BLENDS = os.path.join(OUT, "blend")


def set_clock(body=108, handle=10):
    C.BODY, C.HANDLE = body, handle
    C.F1 = C.F0 + body + 2 * handle - 1
    C.CUT0, C.CUT1 = C.F0 + handle, C.F0 + handle + body - 1
    C.FRAMES = list(range(C.F0, C.F1 + 1))
    return C.FRAMES


def out_path(name, argv=None):
    a = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    return os.path.abspath(a[a.index("--out") + 1]) if "--out" in a else os.path.join(BLENDS, name + ".blend")


def damped_bounce(t, amp, period, tau):
    """Rebounds after an impact at t = 0: |sin| arches (each one a flight away from the stop and back), decaying."""
    import math
    if t <= 0:
        return 0.0
    return amp * math.exp(-t / tau) * abs(math.sin(math.pi * t / period))


def never_still(t, amp):
    """A drift far below a pixel (`amp` in the caller's unit), so a keyed object is never exactly at rest between two
    frames. Cycles with persistent data (kept between frames, as the box renders run) and motion blur together keep a
    stale copy of an object that stops moving: its shadows stay where it last moved (measured on B7 on 28 Nov: the
    shut door rendered black, shadowed by its own open position). An object that never stops is never re-flagged as
    static, so this cannot happen; one that starts moving after a still stretch rendered correctly."""
    import math
    return amp * math.sin(2 * math.pi * t / 1.7 + 0.4)

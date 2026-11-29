"""The plate shots of the cut as real camera moves: which shots, on which stage camera, how many frames, and the move
each one gets. Pure Python (no bpy), so the builder, the checks, the estimate and the packager all read one plan.

    python3 scenes/anim_moves3/plan.py            print the plan (id, stage/camera, frames, move, target speed)

Every shot whose EDL source is a plate (design/edit/EDL_v3_3.json, source.kind == "plate") becomes one moving camera
`cam_<id>` in one blend per stage camera (blend/<stage>/<camera>.blend), so shots of the same plate share a file. A
file runs frames 1..N, N = the shot's frames + a 6-frame handle at each end; the cut uses 7..N-6.

The move is a rig around a pivot (the point the plate frames at the edit's crop centre, or the camera's focus):
  yaw    degrees of arc round the vertical axis through the pivot (+ = the camera moves to its right)
  pitch  degrees of arc round the horizontal axis through the pivot (+ = the camera rises, looking down more)
  dolly  fraction of the camera-to-pivot distance travelled toward the pivot (+ = closer)
  truck  metres along the camera's right (orientation fixed)      ped  metres up (orientation fixed)
  tilt   degrees the camera turns about its own horizontal axis (+ = looks further down)
Each component runs linearly from -0.5 to +0.5 of its value (`centre`: the plate framing is the middle of the shot),
from 0 to 1 (`start`: the plate framing opens the shot) or from -1 to 0 (`end`: it closes the shot), eased only inside
the handles. The builder scales the
whole move so the film's speed measure lands on the shot's target (%/s of frame width), caps it at the limits below
and shrinks it further until no frame of the file shows more void, back faces or set edge than the plate does.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(HERE))
EDL = os.path.join(PROD, "design", "edit", "EDL_v3_4.json")
OUT = os.path.join(PROD, "out", "anim_moves3")
FPS = 24
HANDLE = 6

# EDL speed (the 2D push's %/s) -> the real move's target %/s: fern's median is ~3.2; holds ~2; fast up to ~5
SPEED = {1.6: 2.0, 2.0: 2.0, 3.2: 3.0, 5.5: 4.5}

# the shape of each EDL move as a real one (relative weights; the builder solves the overall scale). Every move
# keeps some arc in it ("rotate the camera around it").
SHAPES = {
    "push_in": dict(dolly=0.10, yaw=3.0),
    "pull_out": dict(dolly=-0.10, yaw=-3.0),
    "truck_left": dict(yaw=-10.0),
    "truck_right": dict(yaw=10.0),
    "pan_left": dict(yaw=-10.0),
    "pan_right": dict(yaw=10.0),
    "tilt_up": dict(pitch=-6.0, yaw=3.0),
    "tilt_down": dict(pitch=6.0, yaw=3.0),
    "crane_down": dict(pitch=-6.0, yaw=4.0),
    "crane_up": dict(pitch=6.0, yaw=4.0),
    "drift": dict(yaw=8.0, dolly=0.03),
    "hold": dict(yaw=6.0, dolly=0.04),
    "chapter": dict(yaw=12.0, dolly=0.04),
}

# caps on the solved move (degrees, fractions, metres): what an arc may reach before it starts to show the set's
# limits; the builder's edge check can only shrink a move further
LIMITS = dict(yaw=20.0, pitch=10.0, dolly=0.30, truck=0.6, ped=0.5, tilt=10.0)
LIMITS_CHAPTER = dict(yaw=28.0, pitch=12.0, dolly=0.25, truck=0.8, ped=0.6, tilt=10.0)

# per-shot choices (merged over the defaults): shape (a dict replacing the EDL shape), target (%/s), limits, anchor
# ("centre" or "start"), pivot ("focus", "ray", or (x, y, z)), lens_k (lens multiplier on top of the crop's zoom),
# safe (True: the set will not support an arc here; the move is a push or a small truck), why (said in the report)
OVERRIDES = {}


# the shots to build: selection_B.txt (option B, the author's 30) unless M3_SELECTION names another file or "all"
def selection():
    sel = os.environ.get("M3_SELECTION", os.path.join(HERE, "selection_B.txt"))
    if sel == "all" or not os.path.exists(sel):
        return None
    ids = []
    for line in open(sel):
        ids.extend(line.split("#", 1)[0].split())
    return set(ids)


def load_overrides():
    path = os.path.join(HERE, "overrides.json")
    if os.path.exists(path):
        OVERRIDES.update(json.load(open(path)))
    return OVERRIDES


def edl():
    return json.load(open(EDL))


def shots(only=None):
    """The plate shots, in cut order, each a dict the builder and the packager use."""
    load_overrides()
    sel = selection()
    out = []
    for s in edl()["shots"]:
        src = s.get("source", {})
        if src.get("kind") != "plate":
            continue
        sid = s["id"]
        if only and sid not in only:
            continue
        if sel is not None and sid not in sel:
            continue
        move = src.get("move") or "hold"
        chapter = sid.endswith("-00")
        if chapter:
            move_key = "chapter"
        else:
            move_key = move if move in SHAPES else "hold"
        speed_edl = src.get("speed")
        target = SPEED.get(speed_edl, 2.0 if speed_edl is None else min(4.5, max(2.0, speed_edl)))
        if chapter:
            target = 2.0
        zoom = src.get("zoom") or [1.0, 1.0]
        c0 = src.get("centre") or [0.5, 0.5]
        c1 = src.get("centre1") or c0
        o = OVERRIDES.get(sid, {})
        body = int(s["frames"])
        d = dict(
            id=sid, chapter=s.get("chapter"), stage=src["stage"], camera=src["camera"], body=body,
            first=1, last=body + 2 * HANDLE, cut=[1 + HANDLE, HANDLE + body], seconds=body / FPS,
            edl_move=move, edl_speed=speed_edl, zoom=list(zoom), centre=list(c0), centre1=list(c1),
            zoom_mid=(zoom[0] + zoom[1]) / 2.0, centre_mid=[(c0[0] + c1[0]) / 2.0, (c0[1] + c1[1]) / 2.0],
            shape=dict(o.get("shape", SHAPES[move_key])), target=o.get("target", target),
            limits=dict(LIMITS_CHAPTER if chapter else LIMITS, **o.get("limits", {})),
            anchor=o.get("anchor", "centre"), pivot=o.get("pivot", "focus"), lens_k=o.get("lens_k", 1.0),
            safe=o.get("safe", False), why=o.get("why", ""), is_chapter=chapter,
            voice=" / ".join(v["text"] for v in s.get("voice", []))[:200],
            type=[t.get("mode") for t in (src.get("type") or [])],
            edge_tol=o.get("edge_tol"), back_tol=o.get("back_tol"), scale=o.get("scale"),
            skip_edge=o.get("skip_edge", False),
        )
        out.append(d)
    return out


def combos(only=None):
    """{(stage, camera): [shots]} in cut order of each combo's first shot."""
    out = {}
    for s in shots(only):
        out.setdefault((s["stage"], s["camera"]), []).append(s)
    return out


def blend_rel(stage, camera):
    return f"blend/{stage}/{camera}.blend"


if __name__ == "__main__":
    tot = 0
    for s in shots():
        tot += s["last"]
        print(f"{s['id']:7s} {s['stage'] + '/' + s['camera']:34s} {s['body']:4d}+{2 * HANDLE} {s['edl_move']:11s} "
              f"-> {s['shape']} @ {s['target']} %/s z {s['zoom_mid']:.2f}")
    print(f"{len(shots())} shots on {len(combos())} stage cameras, {tot} frames with handles")

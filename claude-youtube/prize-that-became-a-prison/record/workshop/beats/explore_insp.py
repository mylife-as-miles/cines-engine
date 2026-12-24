import os, sys, math, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_beats")
import beats_common as BC
C = BC.C
import bpy
from mathutils import Vector, Matrix
BC.set_clock()
t0 = time.time()
mod = C.stage("inspection_room", cast=True)
import rigged
cfg = mod.CAMERAS["handbags_touch"]
C.remove_stage_cameras()
cam = C.moving_camera("probe", [1], [Vector(cfg["loc"])], [Vector(cfg["aim"])], cfg["lens"], cfg["fstop"], focus=cfg["focus"])
cam["stage_camera"] = "handbags_touch"
t1 = time.time()
mod.apply_camera("handbags_touch")
print("APPLY", time.time() - t1, "build", t1 - t0)
S = mod._STATE
tote = S["props"]["handbag-tote"]
print("TOTE", tote.name, tuple(tote.location), tuple(tote.rotation_euler), [c.name for c in tote.children_recursive])
off = S["holders"]["OfficerA"]
print("OFFICER", off.name, tuple(off.location), off.rotation_euler.z, dict(off.items()).keys())
rig = rigged.rig_of(off)
print("RIG", rig.name, rig.scale[:], [b.name for b in rig.pose.bones if b.name.endswith(".R") and ("arm" in b.name or "hand" in b.name)])
for b in ("upper_arm_fk.R", "forearm_fk.R", "hand_fk.R"):
    pb = rig.pose.bones[b]
    print(" BONE", b, pb.rotation_mode, "head", tuple(round(v, 3) for v in rig.matrix_world @ pb.head), "tail", tuple(round(v, 3) for v in rig.matrix_world @ pb.tail), "len", pb.length)
print(" CONS", [(b.name, [c.type for c in b.constraints]) for b in rig.pose.bones if b.name in ("upper_arm_fk.R", "forearm_fk.R", "hand_fk.R", "upper_arm_parent.R")])
print(" IK_FK", rig.pose.bones["upper_arm_parent.R"].get("IK_FK"))
pal = rigged.hand_surface(off, "R")
for k, v in pal.items():
    if v:
        c = sum(v, Vector()) / len(v)
        print(" HAND", k, len(v), tuple(round(x, 3) for x in c), "minz", round(min(p.z for p in v), 3))
mesh = next(o for o in tote.children_recursive if o.type == "MESH")
pts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
print("TOTE bbox", tuple(round(min(p[i] for p in pts), 3) for i in range(3)), tuple(round(max(p[i] for p in pts), 3) for i in range(3)), "TOP", mod.TOP)
print("CASTOBJ", [o.name for o in S["cast"]][:40])
print("BODYKIDS", [o.name for o in off.children_recursive if o.type == "MESH"])
print("CAMERA", cfg)
print("HEM", S.get("tote_hem"))
sc = bpy.context.scene
C.film_settings(exposure=cfg.get("exposure", mod.EXPOSURE), samples=16, res=(640, 360))
sc.render.filepath = "$WORK/beats/insp_probe.png"
sc.render.use_motion_blur = False
sc.frame_set(1)
bpy.ops.render.render(write_still=True)
print("DONE", time.time() - t0)

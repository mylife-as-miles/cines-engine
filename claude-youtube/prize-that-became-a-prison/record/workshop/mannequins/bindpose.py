import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
orig = rigged.pose_figure
def spy(holder, pose=None):
    print("POSE", pose); return orig(holder, pose)
rigged.pose_figure = spy
h = cast.person("D", gender=0.0, height_cm=168, hair="bun")
coat = fit.garment(h, O + "female_overcoat.glb", recolour=(0.16, 0.115, 0.075), snug=None)
body = bpy.data.objects[h["body"]]
for m in body.modifiers:
    if m.name == "hide covered": m.show_render = False
for o in coat:  # show the coat as it was at binding: see-through orange over the body
    m = sk.mat("ghost" + o.name, (1.0, 0.45, 0.1), 0.5); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
    o.data.materials.clear(); o.data.materials.append(m)
for side in (1, -1):
    print("SHOULDER", side, tuple(round(v, 3) for v in rigged.shoulder_world(h, side)))
rig = rigged.rig_of(h)
for k in ("L", "R"):
    print("HAND", k, tuple(round(v, 3) for v in (rig.matrix_world @ rig.pose.bones[f"hand_fk.{k}"].tail)))
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.22, 0.22, 0.23)))
sk.area_light("k", (-1, -3, 3.5), (3, 3), 700).constraints.new("TRACK_TO").target = bpy.data.objects["floor"]
sk.camera((0.0, -3.0, 1.15), (0.0, 0, 1.1), lens=40)
sk.render(sys.argv[-1], 12, (900, 700), exposure=0.0, world=0.15)

import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages")
import bpy
import setkit as sk
sk.reset()
import checkin_hall as ch, rigged

def report(h, tag):
    rig = rigged.rig_of(h)
    bpy.context.view_layer.update()
    for b in ("upper_arm_fk.L", "forearm_fk.L", "hand_fk.L", "upper_arm_fk.R", "hand_fk.R", "head"):
        pb = rig.pose.bones[b]
        hd = rig.matrix_world @ pb.head; tl = rig.matrix_world @ pb.tail
        print(tag, b, "head", tuple(round(v, 3) for v in hd), "tail", tuple(round(v, 3) for v in tl))

poses = {
  "dawnA": ({"head": (6, 10), "chest": (3, 0), "l_arm": (25, 5, 65), "r_arm": (6, 6, 14)}, (0.55, -0.45), 192),
  "dawnB": ({"head": (6, 10), "chest": (3, 0), "l_arm": (20, 8, 60), "r_arm": (6, 6, 14)}, (0.55, -0.40), 192),
}
d = ch.dawn()
for k, (pose, loc, face) in poses.items():
    rigged.pose_figure(d, pose); ch.place(d, (loc[0], loc[1], 0), face); report(d, k)
a = ch.agent()
for k, pose in {"agA": {"head": (16, 30), "chest": (6, 8), "l_arm": (28, 8, 38), "r_arm": (24, 6, 40)},
                "agB": {"head": (16, 30), "chest": (6, 8), "l_arm": (22, 10, 55), "r_arm": (20, 8, 58)}}.items():
    rigged.pose_figure(a, pose); ch.place(a, (0.02, 1.12, 0), 10); report(a, k)

"""The raised hand as numbers: every skin point near it with its weights per hand segment, in the world, at the pose the figure has;
   the joints; the head's and the cuff's points; the hair's strands near the hand."""
import sys, time
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [R + "/../../noir-kit", R, R + "/stages", R + "/cast"]
import bpy, numpy as np, setkit as sk, cast_link
from mathutils import Vector
sk.reset(); who = cast_link.place("parent", "stand", turn_deg=-8.0)
arm = bpy.data.objects["parent_rig"]; body = bpy.data.objects["parent_Fitted_body"]
import beyond_rig as br, poses
print("constraints", [(b.name, [c.type for c in b.constraints]) for b in arm.pose.bones if b.constraints][:5], "drivers", bool(arm.animation_data and arm.animation_data.drivers), "body drivers", bool(body.data.shape_keys))
am = body.modifiers["Armature"]; print("preserve volume", am.use_deform_preserve_volume, "bone envelopes", am.use_bone_envelopes, "vg", am.use_vertex_groups)
F = ("thumb", "index", "middle", "ring", "pinky"); seg = ["hand_r"] + [f"{f}_0{i}_r" for f in F for i in (1, 2, 3)]
def segment(b):
    while b is not None:
        if b.name in seg: return seg.index(b.name)
        b = b.parent
    return -1
segof = {b.name: segment(b) for b in arm.pose.bones}
for s in seg: print(s, [n for n, k in segof.items() if k == seg.index(s)][:14])
g = {i.index: i.name for i in body.vertex_groups}
W = arm.matrix_world; Bw = body.matrix_world
M = {b.name: np.array(W @ b.matrix @ b.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ Bw) for b in arm.pose.bones}
idx, P, WT, chk = [], [], [], []
dg = bpy.context.evaluated_depsgraph_get(); 
mask = body.modifiers.get("Hide under clothes"); print("mask", mask.vertex_group if mask else None, mask.invert_vertex_group if mask else None)
mg = body.vertex_groups[mask.vertex_group].index if mask and mask.vertex_group else -1
hidden = []
for v in body.data.vertices:
    gs = [(g[x.group], x.weight) for x in v.groups if g[x.group] in segof and x.weight > 0]
    if not gs: continue
    if sum(w for n, w in gs if segof[n] >= 0) < 0.02 and not any(n.startswith("lowerarm") and n.endswith("_r") for n, _ in gs): continue
    tot = sum(w for _, w in gs); co = np.array([*v.co, 1.0]); p = np.zeros((len(seg) + 1, 3)); w_ = np.zeros(len(seg) + 1)
    for n, w in gs:
        k = segof[n]; k = len(seg) if k < 0 else k; p[k] += (w / tot) * (M[n] @ co)[:3]; w_[k] += w / tot
    idx.append(v.index); P.append(p); WT.append(w_); hidden.append(any(x.group == mg and x.weight > .5 for x in v.groups))
idx, P, WT = np.array(idx), np.array(P), np.array(WT)
pos = P.sum(1)
mask.show_viewport = False; bpy.context.view_layer.update(); ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
E = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", E); E = E.reshape(-1, 3); E = (np.array(Bw) @ np.c_[E, np.ones(len(E))].T).T[:, :3]
print("skinning matches the real one: max error mm", 1000 * np.abs(E[idx] - pos).max(), "points", len(idx))
tri = np.array([list(p.vertices) for p in ev.polygons], dtype=object); inv = -np.ones(len(E), int); inv[idx] = np.arange(len(idx))
faces = [[inv[i] for i in f] for f in tri if all(inv[i] >= 0 for i in f)]; T = np.array([[f[0], f[k], f[k + 1]] for f in faces for k in range(1, len(f) - 1)])
J = np.array([list(W @ arm.pose.bones[s].head) for s in seg]); 
headpts = E[(E[:, 2] > 1.36) & (E[:, 2] < 1.70)]; head_idx = np.where((E[:, 2] > 1.36) & (E[:, 2] < 1.70))[0]
far = np.setdiff1d(head_idx, idx); headpts = E[far]
hinv = -np.ones(len(E), int); hinv[far] = np.arange(len(far)); hf = [[hinv[i] for i in f] for f in tri if all(hinv[i] >= 0 for i in f)]; HT = np.array([[f[0], f[k], f[k + 1]] for f in hf for k in range(1, len(f) - 1)])
c = bpy.data.objects["parent_cardigan"]; C = np.empty(len(c.data.vertices) * 3); c.data.vertices.foreach_get("co", C); C = (np.array(c.matrix_world) @ np.c_[C.reshape(-1, 3), np.ones(len(c.data.vertices))].T).T[:, :3]
near = np.linalg.norm(C - J[0], axis=1) < .13
h = bpy.data.objects["parent_hair"]; n = len(h.data.points); Hp = np.empty(n * 3, np.float32); h.data.points.foreach_get("position", Hp); Hp = (np.array(h.matrix_world) @ np.c_[Hp.reshape(-1, 3), np.ones(n)].T).T[:, :3].astype(np.float32)
ph = who.phones[0]; e, up, fwd, right = poses.ear(arm, -1)
print("ear", e, "up", up, "fwd", fwd, "right", right); print("strands", len(h.data.curves), "points", n)
np.savez_compressed("$WORK/gmr/ear/hand.npz", idx=idx, P=P.astype(np.float32), W=WT.astype(np.float32), T=T, J=J, seg=np.array(seg), head=headpts, headT=HT, cuff=C[near], hair=Hp, npts=n // len(h.data.curves), phone=np.array(ph.matrix_world), ear=np.array([list(e), list(up), list(fwd), list(right)]), hidden=np.array(hidden), elbow=np.array(list(W @ arm.pose.bones["lowerarm_r"].head)), tips=np.array([list(W @ arm.pose.bones[f"{f}_03_r"].tail) for f in F]))

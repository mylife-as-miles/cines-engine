import sys
ROOT = "/home/user/cines-engine/claude-youtube"
sys.path.insert(0, ROOT + "/noir-kit"); sys.path.insert(0, ROOT + "/prize-that-became-a-prison/scenes/stages")
import bpy
import setkit as sk
sk.reset()
import checkin_hall as ch
d = ch.dawn()
body = bpy.data.objects[d["body"]]
print("P3 body", body.name, "verts", len(body.data.vertices), "groups", len(body.vertex_groups), "mods", [(m.name, m.type, m.show_viewport) for m in body.modifiers])
names = {g.index: g.name for g in body.vertex_groups}
cnt = {}
for vo in body.data.vertices[:]:
    if vo.groups:
        g = max(vo.groups, key=lambda e: e.weight)
        n = names.get(g.group, "?")
        if n.endswith(".L") and ("hand" in n or "palm" in n or "f_" in n or "thumb" in n):
            cnt[n] = cnt.get(n, 0) + 1
print("P3 hand groups", cnt)
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg); me = ev.to_mesh(); print("P3 eval verts", len(me.vertices)); ev.to_mesh_clear()
hv = ch._hand_verts(d, "L")
print("P3 hv", {k: len(v) for k, v in hv.items()})

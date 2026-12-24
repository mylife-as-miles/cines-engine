import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
a = sys.argv[sys.argv.index("--") + 1:]
neck, head, fwd, grow = float(a[0]), float(a[1]), float(a[2]), float(a[3])
sk.reset()
import home
home.UPPER["neck"] = (neck, 0); home.UPPER["head"] = (head, 3)
home.SOLVE.update(home.UPPER)
_se = home.seat_eyes
home.seat_eyes = lambda h, forward=0.003, grow=1.1, _f=fwd, _g=grow: _se(h, forward=_f, grow=_g)
home.build(cast=True)
names = [o.name for o in bpy.data.objects if o.name.startswith("Dawn") and o.type == "MESH"]
for n in names:
    for m in bpy.data.objects[n].modifiers:
        if m.type == "SUBSURF":
            m.levels = m.render_levels
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
cam = Vector(home.CAMERAS["kitchen"]["loc"])
sc = bpy.context.scene
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    e = bpy.data.objects[n]
    ws = [e.matrix_world @ v.co for v in e.data.vertices]
    c = sum(ws, Vector()) / len(ws); r = max((w - c).length for w in ws)
    ev = e.evaluated_get(dg); me = ev.to_mesh()
    ce = sum((ev.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices); ev.to_mesh_clear()
    f = (c - cam).normalized(); rt = f.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(f)
    cnt = {}
    N = 41
    for i in range(N):
        for j in range(N):
            u, v = (i / (N - 1) - 0.5) * 2.6 * r, (j / (N - 1) - 0.5) * 2.6 * r
            if u * u + v * v > (1.3 * r) ** 2:
                continue
            d = ((c + rt * u + up * v) - cam).normalized()
            hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, cam, d)
            k = ob.name if hit else "none"
            if hit and ob.name == n:
                scr = bpy.data.objects["lap_screen"].matrix_world.translation
                p = loc + nrm * 0.0005
                h2 = sc.ray_cast(dg, p, (scr - p).normalized())
                k += "(lit)" if (not h2[0] or h2[4].name.startswith("lap_screen") or (h2[1] - p).length > (scr - p).length - 0.01) else "(shadow:" + h2[4].name + ")"
            if hit and nrm.dot(d) > 0:
                k += "(BACK)"
            elif hit and (loc - cam).length > (c - cam).length + 0.03:
                k += "(behind)"
            cnt[k] = cnt.get(k, 0) + 1
    print(f"EYEPROBE neck {neck} head {head} fwd {fwd} grow {grow} {n} data-centre {tuple(round(x,3) for x in c)} eval-centre {tuple(round(x,3) for x in ce)} r {r:.4f}: {cnt}", flush=True)

exec(open("check.py").read().split("for n, c in mod.CAMERAS.items():")[0])
import map_table_set as st
for n in ("string_low", "string_low_amber", "sheet"):
    c = mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"]); cam["stage_camera"] = n
    st.lamp(c.get("lamp", n if n in st.LAMP_MARKS else "sheet")); st.set_string(c.get("string", "cold"))
    bpy.context.view_layer.update()
    md = mod.frame_metadata(n, sc, (1280, 720))
    print(n, "focus", md["focus_m"], "pins", {k: (v["head_px"]) for k, v in md["pins"].items()}, "lift", md["corner_lift_m"])
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in st.OBJ["lamp"]:
        ev = ob.evaluated_get(dg)
        qs = [world_to_camera_view(sc, sc.camera, ev.matrix_world @ Vector(b)) for b in ev.bound_box]
        ins = [q for q in qs if q.z > 0 and -0.02 <= q.x <= 1.02 and -0.02 <= q.y <= 1.02]
        if ins: print("  LAMP PART NEAR/IN FRAME", ob.name, [(round(q.x,2), round(1-q.y,2)) for q in ins][:3])
    # string clearance over the paper along the span
    a, b = st.OBJ["span"]
    import math
    worst = 1
    for i in range(101):
        p = a + (b - a) * (i / 100)
        cth, sth = math.cos(math.radians(-st.SHEET_TURN)), math.sin(math.radians(-st.SHEET_TURN))
        dx, dy = p.x - st.SHEET_C[0], p.y - st.SHEET_C[1]
        lx, ly = cth * dx - sth * dy, sth * dx + cth * dy
        worst = min(worst, p.z - st.PAPER_TOP - st.paper_lift(lx, ly))
    print("  min clearance string axis over paper (m)", round(worst, 5))

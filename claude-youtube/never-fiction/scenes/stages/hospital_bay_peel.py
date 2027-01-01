"""A finished picture taken apart into sheets, front to back, for a clip whose camera really goes round its things.

    heavy $BPY -I scenes/stages/hospital_bay_peel.py -- <shot id> [--res 1280x720] [--spp 24] [--beside <final without .png>] [--more]

The picture itself stays as it is. For every set of things (`sets`, the nearest first) this tool makes
    its matte       how much of each pixel it covers, lens blur and the fine edge included (every object white or black, no light),
    what it hides   the same picture without it, for the camera only: its light and shadows stay. Rendered just where it stood,
    its own depth.
The last of these pictures is the empty place: whatever a moving camera uncovers comes from there, never from a picture with somebody in it.
Somebody who moves gets a matte for every step of hospital_bay_living.py. All goes into <final>.sheets.npz; hospital_bay_relight.Sheets
puts it together again. --more: only the sets that <final>.sheets.npz does not have yet are made, behind those it has. At the clip's first picture, where the camera stands as in the still, that gives back the still.
"""
import importlib
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..", "noir-kit")]
OUT = os.path.join(HERE, "..", "..", "out", "stages")
# sets: names as they are, with * as they begin, or the tag `only` of a person
CHAIR = ("chair *", "seat cushion*", "back cushion*", "back stile*", "back rail*", "webbing*")
SHOTS = {
    "0.01a": dict(place="hospital_bay", cam="him", final="final_him_night", sets=(("chair a", "chair b"), ("curtain",), ("blanket",), ("student",), ("trolley",)), who="student"),
    "2.27b": dict(place="hospital_bay", cam="him_far", final="final_him_far_night", sets=(("chair a", "chair b"), ("curtain",), ("blanket",), ("student",), ("trolley",)), who="student"),
    "2.01a": dict(place="student_room", cam="him", final="final_him_tv", sets=(("student",),), who="student"),
    "2.04a": dict(place="teaching_lab", cam="him", final="final_him_day", sets=(("student",),), who="student"),
    "0.05a": dict(place="student_room", cam="wall", final="final_wall_tv", sets=(("set *", "stand *"), CHAIR)),
}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    s = SHOTS[a[0]]
    res = tuple(int(v) for v in opt("--res", "1280x720").split("x"))
    spp = int(opt("--spp", 24))
    out = os.path.abspath(opt("--beside", os.path.join(OUT, s["place"], s["final"])))
    sys.argv = [sys.argv[0], "--", s["place"], s["cam"], out + ".png"]
    import bpy
    import numpy as np
    from mathutils import Vector
    import setkit as sk
    sk.reset()
    import hospital_bay_kit as kit
    import hospital_bay_layers as ll
    mod = importlib.import_module(s["place"])
    mod.build()
    import detail
    detail.dress(s["place"], s["cam"])
    sc, (W, H) = bpy.context.scene, res
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    c = mod.CAMERAS[s["cam"]]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    focus = c.get("focus") if c.get("focus") in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0), **({"clip_end": c["clip_end"]} if "clip_end" in c else {}))
    cam["stage_camera"] = s["cam"]
    SOLID = ("MESH", "CURVES", "CURVE")

    def one_of(o, names):
        while o is not None:
            if o.get("only") in names or any(o.name.startswith(n[:-1]) if n.endswith("*") else o.name == n for n in names):
                return True
            o = o.parent
        return False

    def matte(k, box, samples=72):
        """How much of every pixel the things of set k cover, as the camera sees them now; only inside the box (left, top, right, bottom)."""
        vl, cy, r, t0 = bpy.context.view_layer, sc.cycles, sc.render, time.time()
        names, before = ll.groups(), sc.compositing_node_group
        was = [(o, q, getattr(o, q)) for o, qs in (
            (cy, ("samples", "use_adaptive_sampling", "max_bounces", "diffuse_bounces", "glossy_bounces", "transmission_bounces", "volume_bounces", "use_denoising")),
            (r, ("resolution_x", "resolution_y", "filepath", "use_compositing", "use_border", "border_min_x", "border_max_x", "border_min_y", "border_max_y")), (vl, ("material_override",))) for q in qs]
        lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render]
        mat = bpy.data.materials.new("matte only")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        info, same, em, end = (nt.nodes.new(q) for q in ("ShaderNodeObjectInfo", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
        same.operation, same.inputs[1].default_value, same.inputs[2].default_value = "COMPARE", float(k), 0.25
        nt.links.new(info.outputs["Object Index"], same.inputs[0])
        nt.links.new(same.outputs[0], em.inputs["Strength"])
        nt.links.new(em.outputs[0], end.inputs["Surface"])
        mat.cycles.emission_sampling = "NONE"
        tmp = tempfile.mkdtemp(prefix="matte_", dir=ll.TMP if os.path.isdir(ll.TMP) else None)
        tree = bpy.data.node_groups.new("matte", "CompositorNodeTree")
        try:
            for n in names:
                vl.lightgroups.remove(vl.lightgroups[n])
            for o in lamps:
                o.hide_render = True
            vl.material_override = mat
            cy.samples, cy.use_adaptive_sampling, cy.use_denoising = samples, False, False
            cy.max_bounces = cy.diffuse_bounces = cy.glossy_bounces = cy.transmission_bounces = cy.volume_bounces = 0
            r.resolution_x, r.resolution_y, r.use_compositing, r.use_border, r.filepath = W, H, True, True, os.path.join(tmp, "plate.png")
            r.use_crop_to_border = False
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / W, box[2] / W, (H - box[3]) / H, (H - box[1]) / H
            tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl, end_, wr = (tree.nodes.new(q) for q in ("CompositorNodeRLayers", "NodeGroupOutput", "CompositorNodeOutputFile"))
            rl.scene = sc
            tree.links.new(rl.outputs["Image"], end_.inputs["Image"])
            wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
            wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "32", "ZIP"
            wr.file_output_items.clear()
            wr.directory, wr.file_name = tmp, "m_"
            item = wr.file_output_items.new("RGBA", "matte")
            tree.links.new(rl.outputs["Image"], wr.inputs[item.name])
            sc.compositing_node_group = tree
            bpy.ops.render.render(write_still=True)
            f = next(os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr"))
            m = np.clip(ll._array(f, res)[..., 0], 0, 1).astype(np.float32)
        finally:
            sc.compositing_node_group = before
            bpy.data.node_groups.remove(tree)
            shutil.rmtree(tmp, ignore_errors=True)
            for n in names:
                vl.lightgroups.add(name=n)
            for o in lamps:
                o.hide_render = False
            for o, q, v in was:
                setattr(o, q, v)
            bpy.data.materials.remove(mat)
        print(f"MATTE {k}: {100 * m.mean():.1f} % of the picture, {time.time() - t0:.0f} s", flush=True)
        return m

    def peel(*_, **__):
        sc.render.engine = "CYCLES"
        ll.cycles(sc, spp, res)
        bpy.context.view_layer.use_pass_z = bpy.context.view_layer.use_pass_object_index = True
        sc.render.use_persistent_data = True
        t0, r = time.time(), sc.render
        who = kit.PEOPLE.get(s.get("who"))
        if who:
            who.second(0.0)
        things = [o for o in bpy.data.objects if o.type in SOLID and not o.hide_render and o.visible_camera]
        mine, left = {}, things
        for k, names in enumerate(s["sets"], 1):                                     # a thing belongs to the nearest set that names it
            mine[k] = [o for o in left if one_of(o, names)]
            left = [o for o in left if o not in mine[k]]
        for k, os_ in mine.items():
            for o in os_:
                o.pass_index = k
        keep, n = {"_sets": np.array([" ".join(q) for q in s["sets"]]), "_res": np.array([W, H])}, 0
        have = 0
        if "--more" in a:
            with np.load(out + ".sheets.npz") as q:
                have = len(q["_sets"])
                if [str(v) for v in q["_sets"]] != [" ".join(v) for v in s["sets"][:have]] or tuple(q["_res"]) != res:
                    raise SystemExit("the sheets that are there are of other sets")
                keep = {**{v: q[v] for v in q.files}, "_sets": keep["_sets"]}
            for k in range(1, have + 1):
                for o in mine[k]:
                    o.visible_camera = False
        for k, names in enumerate(s["sets"], 1):
            if k <= have:
                continue
            z = ll.clean_depth()
            ids = ll.LAST["ids"]
            put = lambda v: v[((np.arange(H) + 0.5) * v.shape[0] / H).astype(int)][:, ((np.arange(W) + 0.5) * v.shape[1] / W).astype(int)]
            is_ = put(ids) == k
            if is_.sum() < 20:
                print(f"SHEET {k} {names}: not in the picture", flush=True)
                continue
            y, x = np.nonzero(is_.any(1))[0], np.nonzero(is_.any(0))[0]
            b = (max(0, x[0] - 30), max(0, y[0] - 30), min(W, x[-1] + 31), min(H, y[-1] + 31))      # 30: as soft as the lens makes a near edge
            m = matte(k, b)
            keep[f"z{k}"] = np.where(put(ids) == k, put(z.astype(np.float32)), 0).astype(np.float32)
            keep[f"a{k}"] = (m * 65535 + 0.5).astype(np.uint16)
            if who and s["who"] in names:
                keep["_figure"] = np.array(k)
                f = out + ".live.npz"
                if os.path.exists(f):
                    with np.load(f) as q:
                        ks, lb = q["_keys"], [int(v) for v in q["_box"]]
                    got = [m[lb[1]:lb[3], lb[0]:lb[2]]]
                    for v in ks[1:]:
                        who.second(float(v))
                        got.append(matte(k, lb, 32)[lb[1]:lb[3], lb[0]:lb[2]])
                    who.second(0.0)
                    keep["_steps"] = (np.stack(got) * 65535 + 0.5).astype(np.uint16)
            for o in mine[k]:
                o.visible_camera = False
            bpy.context.view_layer.update()                                          # what lies on these things and is not one of them would hang in the air behind them
            ends = lambda o: np.array([o.matrix_world @ Vector(v) for v in o.bound_box])
            E = np.concatenate([ends(o) for o in mine[k]])
            lo, hi, alone = E.min(0), E.max(0), []
            for o in left:
                e = ends(o)
                if np.all(e.min(0) > lo - 0.03) and np.all(e.max(0) < hi + 0.03):
                    alone.append(o.name)
            print(f"INSIDE {names[0]} and not of it: {alone}", flush=True)
            zone = ll.wider(m > 0.004, 4)
            y, x = np.nonzero(zone.any(1))[0], np.nonzero(zone.any(0))[0]
            b = (max(0, x[0] - 10), max(0, y[0] - 10), min(W, x[-1] + 11), min(H, y[-1] + 11))
            r.use_border, r.use_crop_to_border = True, False
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0] / W, b[2] / W, (H - b[3]) / H, (H - b[1]) / H
            L = ll.render_layers(spp, res, c.get("skip", ()), noise=0.03)
            r.use_border = False
            t = ll.blur(zone.astype(np.float32), 1.6)
            t = np.where(zone > 0, np.clip(2 * t - 0.9, 0, 1), 0)
            t = np.maximum(t, (m > 0.004).astype(np.float32))
            cut = np.s_[b[1]:b[3], b[0]:b[2]]
            keep[f"b{k}"], keep[f"t{k}"] = np.array(b), t[cut].astype(np.float16)
            for g, v in L.items():
                keep[f"p{k}_{g}"] = np.minimum(v[cut], 6e4).astype(np.float16)
            n += 1
            print(f"SHEET {k} {names[0]}: {len(mine[k])} things, box {b}", flush=True)
        keep["_empty"] = ll.clean_depth().astype(np.float32)
        np.savez_compressed(out + ".new.npz", **keep)
        os.replace(out + ".new.npz", out + ".sheets.npz")
        print(f"PEELED {a[0]}: {n} sheets and the empty place, {time.time() - t0:.0f} s", flush=True)

    ll.LIVE = peel
    sk.render(out + ".png", spp, res, exposure=c.get("exposure", -2.0))


if __name__ == "__main__":
    main()

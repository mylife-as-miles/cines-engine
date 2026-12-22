"""Cast sheet renders: one saved character (<cid>-<pose>.blend from assemble.py) rendered in Cycles at low samples,
at the film's angle and at the reference angles, in the editor's own materials or in the channel's stone finish.

    $BPY -I sheet.py -- <cid> <pose> <look: editor|stone|silhouette> <out_dir> [shot ...]

Run it through the render lock: flock /tmp/cines_render.lock nice -n 10 $BPY -I sheet.py -- ...
The teen is only ever framed from behind; her front reference is a flat silhouette (look 'silhouette'), and her
face check renders the head from the film's own cameras only. No Epic data in this file.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT = os.environ.get("CAST_OUT", "/home/user/BeyondEngine/Projects/521-cast")
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
SAMPLES = int(os.environ.get("SHEET_SAMPLES", "32"))

# The channel's stone finish (claude-youtube/noir-kit/cast.py and prize-that-became-a-prison/scenes/people.py)
STONE = (0.5, 0.5, 0.51)
FABRIC_SPEC, FABRIC_ROUGH = 0.2, 0.85                        # cloth tones are cast_spec.json's "stone", as they are

# shot: (yaw from the front in degrees, camera height in metres or None for level, what to frame, size, lens)
# yaw 0 looks at the face, 180 at the back; the character faces -Y and +X is their left.
FULL = (720, 900)
CROP = (560, 560)
SHOTS = {
    ("teen", "sit_floor"): {
        "film_call": (158, 0.95, "body", FULL, 50),          # basement_room.call: behind, a little to one side
        "film_call_wide": (164, 0.45, "body", FULL, 50),     # call_wide: further back and lower
        "face_call": (158, 0.95, "head@body", CROP, 50),     # face check: the film camera itself, long lens on
        "face_call_wide": (164, 0.45, "head@body", CROP, 50),  # the head, at both film cameras
        "hands_over": (180, 1.75, "hands", CROP, 50),         # from above and behind: hands and phone back
        "front": (0, None, "body", FULL, 50),                # silhouette look only
    },
    ("teen", "stand"): {
        "film": (180, 1.45, "body", FULL, 50),
        "face_film": (180, 1.45, "head@body", CROP, 50),
        "front": (0, None, "body", FULL, 50),
    },
    ("parent", "call_hold"): {
        "film": (174, 1.4, "body", FULL, 50),                # gamer_room.parent_call: from behind
        "hands_film": (174, 1.4, "hands", CROP, 50),
        "hands_ref": (35, 1.25, "hands", CROP, 50),
        "front": (0, None, "body", FULL, 50),
    },
    ("parent", "stand"): {
        "film": (180, 1.55, "body", FULL, 50),               # gamer_room.parent: hallway, from behind
        "hand_ref": (-75, 1.6, "phone", CROP, 50),           # from her right: the hand that holds it
        "front": (0, None, "body", FULL, 50),
    },
    ("agent_a", "seated"): {
        "film": (55, 1.3, "body", FULL, 50),                 # call_room: leaning to the laptop
        "over": (200, 1.55, "body", FULL, 50),               # call_room.over: over the shoulder
        "front": (0, None, "body", FULL, 50),
    },
    ("agent_b", "stand"): {
        "film": (28, 0.9, "body", FULL, 50),                 # low angle, front three-quarter
        "front": (0, None, "body", FULL, 50),
    },
    ("agent_c", "stand"): {
        "film": (-35, 1.6, "body", FULL, 50),                # by the blinds, background
        "front": (0, None, "body", FULL, 50),
    },
    ("deputy", "seated"): {
        "film": (180, 1.4, "body", FULL, 50),
        "front": (0, None, "body", FULL, 50),
    },
    ("mother", "stand"): {
        "film": (180, 1.55, "body", FULL, 50),
        "front": (0, None, "body", FULL, 50),
    },
}

for (_c, _p), _s in SHOTS.items():                              # the turnaround used to check the clothes
    if _c == "teen":
        _s["back"], _s["back34"] = (180, None, "body", FULL, 50), (218, None, "body", FULL, 50)
    else:
        _s["side"], _s["back"] = (90, None, "body", FULL, 50), (180, None, "body", FULL, 50)


def char_objects(cid):
    return [o for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.name.startswith(cid + "_")]


def phones():
    return [o for o in bpy.data.objects if o.get("cast_prop") and "phone" in o.name]


def world_points(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        step = max(1, len(me.vertices) // 4000)
        pts += [mw @ me.vertices[i].co for i in range(0, len(me.vertices), step)]
        ev.to_mesh_clear()
    return pts


def frame_of(cid, what):
    """(centre, radius) of what the shot frames."""
    arm = bpy.data.objects[f"{cid}_rig"]
    bone = lambda n: arm.matrix_world @ arm.pose.bones[n].head  # noqa: E731
    if what == "head":
        M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
        return bone("head") + M.col[0].normalized() * 0.09, 0.2
    if what == "hands":
        c = (bone("hand_l") + bone("hand_r")) / 2
        ph = phones()
        if ph:
            c = (c + ph[0].matrix_world.translation) / 2
        return c, 0.24
    if what == "phone":
        ph = phones()
        return (ph[0].matrix_world.translation if ph else bone("hand_r")), 0.2
    pts = world_points(char_objects(cid) + phones())
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2
    return c, max((hi - lo).length / 2, 0.3)


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def area(name, loc, target, power, size, color=(1, 1, 1)):
    li = bpy.data.lights.new(name, "AREA")
    li.energy, li.size, li.color = power, size, color
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def studio(silhouette=False):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (1, 1, 1, 1) if silhouette else (0.035, 0.036, 0.04, 1)
    bg.inputs["Strength"].default_value = 1.0
    if not silhouette:
        me = bpy.data.meshes.new("sheet_floor")
        s = 6.0
        me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
        fl = bpy.data.objects.new("sheet_floor", me)
        sc.collection.objects.link(fl)
        m = bpy.data.materials.new("sheet floor")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.11, 0.11, 0.115, 1)
        b.inputs["Roughness"].default_value = 0.9
        me.materials.append(m)
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = SAMPLES
    cy.use_adaptive_sampling = True
    cy.max_bounces = 6
    cy.transparent_max_bounces = 48
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    if silhouette:
        sc.view_settings.view_transform = "Standard"


def principled(m):
    if not m or not m.node_tree:
        return None
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def set_flat(m, rgb, rough, spec=None, keep_normal=True):
    """Recolour a material in place: flat base colour and roughness, alpha kept (hair cards, brows, lashes)."""
    b = principled(m)
    if b is None:
        return False
    nt = m.node_tree
    for name in ("Base Color", "Roughness", "Subsurface Weight", "Coat Weight", "Sheen Weight", "Emission Color"):
        if name in b.inputs:
            for l in list(b.inputs[name].links):
                nt.links.remove(l)
    if not keep_normal and b.inputs["Normal"].links:
        nt.links.remove(b.inputs["Normal"].links[0])
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    for name in ("Subsurface Weight", "Coat Weight", "Sheen Weight"):
        if name in b.inputs:
            b.inputs[name].default_value = 0.0
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = 0.0
    if spec is not None and "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    return True


def stone_material(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


SMALL = {"button": (0.035, 0.036, 0.039), "hole": (0.006, 0.006, 0.006), "socks": (0.055, 0.056, 0.060),
         "shirt button": (0.26, 0.27, 0.29), "metal": (0.20, 0.20, 0.21), "belt": (0.032, 0.032, 0.034)}


def stone_look(cid):
    st = SPEC[cid].get("stone", {})
    hair_rgb = tuple(st.get("hair", (0.2, 0.2, 0.21)))
    done = set()
    strands = [o for o in char_objects(cid) if o.type == "CURVES"]
    if strands and any(nd.type == "VALUE" or "look" in nd.name.lower() for o in strands for m in o.data.materials if m and m.node_tree
                       for nd in m.node_tree.nodes):
        import hair
        hair.set_look(cid, "stone")                                  # hair.py's own stone finish
        done |= {m.name for o in char_objects(cid) if "hair" in o.name.lower() for m in o.data.materials if m}
    for o in char_objects(cid):
        n = o.name[len(cid) + 1:].lower()
        if o.type == "CURVES":
            if any(m and m.name in done for m in o.data.materials):
                continue
            o.data.materials.clear()
            o.data.materials.append(stone_material(f"{cid} stone hair strands", hair_rgb))
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done:
                continue
            done.add(m.name)
            if "hair" in n or "brow" in n or "lashes" in n:
                set_flat(m, hair_rgb, 0.6)
            elif "body" in n or "eye" in n or "teeth" in n:
                set_flat(m, STONE, 0.6)                              # skin, blank stone eyes, teeth
            elif "shoes" in n:
                set_flat(m, tuple(st.get("shoes", (0.045, 0.043, 0.042))), 0.5, spec=0.3)
            else:
                full = m.name[len(cid) + 1:] if m.name.startswith(cid + " ") else ""
                if full in SMALL:                                    # buttons, socks, buckles
                    set_flat(m, SMALL[full], 0.45, spec=0.3)
                    continue
                key = full.split(" ")[0]                             # the editor's garments: "trousers seams", "top cord"
                if key not in st:
                    key = "top" if "top" in st else next((k for k in ("jacket", "coat", "cardigan", "shirt")
                                                         if k in st), None)
                rgb = tuple(st[key]) if key else (0.03, 0.03, 0.03)
                set_flat(m, rgb, FABRIC_ROUGH, spec=FABRIC_SPEC)


def _lin(h):
    c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def color_look(cid):
    """Full colour (the author, 22 Dec 2026): real skin, eyes, hair and brows as Beyond Engine built them, and every
    garment in cast_spec.json's "color". The weave, seams and stitching stay: only the yarn's colour changes."""
    pal = {k: v for k, v in SPEC[cid].get("color", {}).items() if not k.startswith("_")}
    import hair
    hair.set_look(cid, "editor")
    done = set()
    for o in char_objects(cid):
        n = o.name[len(cid) + 1:].lower()
        if o.type == "CURVES" or any(w in n for w in ("hair", "brow", "lashes", "body", "eye", "teeth")):
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done or not m.name.startswith(cid + " "):
                continue
            done.add(m.name)
            key, _, part = m.name[len(cid) + 1:].partition(" ")
            if m.name[len(cid) + 1:] in SMALL and key not in pal:
                continue                                             # buttons, holes, buckles keep their own
            if key not in pal or part in ("hardware", "button"):
                continue
            rgb = _lin(pal[key])
            k = {"cord": 1.5, "cords": 0.9, "stitching": 1.25, "stitches": 1.6, "thread": 0.8, "seams": 0.8, "rubber": 1.0}.get(part, 1.0)
            rgb = tuple(min(0.9, c * k) for c in rgb)
            b = principled(m)
            if b is None:
                continue
            src = b.inputs["Base Color"].links[0].from_node if b.inputs["Base Color"].links else None
            if src is not None and src.type == "HUE_SAT" and not src.inputs["Color"].links:
                src.inputs["Color"].default_value = (*rgb, 1)        # our cloth: the fleck in the yarn stays
            else:                                                    # the editor's garments
                for l in list(b.inputs["Base Color"].links):
                    m.node_tree.links.remove(l)
                b.inputs["Base Color"].default_value = (*rgb, 1)
            if "Sheen Tint" in b.inputs and not b.inputs["Sheen Tint"].links:
                b.inputs["Sheen Tint"].default_value = (*(0.5 + 0.5 * c for c in rgb), 1)
    return sorted(done)


def silhouette_look():
    """Every surface flat black, hair cards and lashes keeping their alpha: a cut-out shape on white."""
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or \
            next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None:
            continue
        b = principled(m)
        alpha_src = b.inputs["Alpha"].links[0].from_socket if b and b.inputs["Alpha"].links else None
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0, 0, 0, 1)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        if alpha_src is not None:
            nt.links.new(alpha_src, mix.inputs["Fac"])
        else:
            mix.inputs["Fac"].default_value = 1.0
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        for l in list(out.inputs["Surface"].links):
            nt.links.remove(l)
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for o in bpy.data.objects:
        if o.type == "CURVES":
            m = bpy.data.materials.new("sil strands")
            m.use_nodes = True
            nt = m.node_tree
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (0, 0, 0, 1)
            nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
            o.data.materials.clear()
            o.data.materials.append(m)
        if o.get("cast_prop") and "phone" not in o.name:
            o.hide_render = True


def camera(name, yaw, height, centre, radius, size, lens):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_fit = "AUTO"
    ob = bpy.data.objects.new(name, cam)
    sc.collection.objects.link(ob)
    fov = 2 * math.atan(18.0 / lens)
    dist = radius / math.sin(fov / 2) * 1.08
    d = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    z = centre.z if height is None else height
    # keep the distance to the target whatever the height
    dz = z - centre.z
    horiz = math.sqrt(max(dist * dist - dz * dz, (0.35 * dist) ** 2))
    ob.location = centre + d * horiz + Vector((0, 0, dz))
    look_at(ob, centre)
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    return ob, d


def lights_for(centre, d, radius):
    """Key, fill and rim placed from the camera's side, so a back view is lit as well as a front one."""
    for o in [o for o in bpy.data.objects if o.name.startswith("sheet_light")]:
        bpy.data.objects.remove(o)
    side = Vector((-d.y, d.x, 0))
    r = max(radius, 0.6) * 3.2
    area("sheet_light_key", centre + (d * 0.8 + side * 0.6).normalized() * r + Vector((0, 0, r * 0.6)), centre,
         85 * (r / 3) ** 2, 2.0, (1.0, 0.97, 0.93))
    area("sheet_light_fill", centre + (d * 0.8 - side * 0.9).normalized() * r + Vector((0, 0, r * 0.2)), centre,
         28 * (r / 3) ** 2, 3.0, (0.92, 0.95, 1.0))
    area("sheet_light_rim", centre - d * r + side * 0.3 * r + Vector((0, 0, r * 0.7)), centre,
         65 * (r / 3) ** 2, 1.5)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    cid, pose, look, out_dir = argv[:4]
    wanted = argv[4:]
    shots = SHOTS[(cid, pose)]
    if cid == "teen" and look != "silhouette":
        shots = {k: v for k, v in shots.items() if k != "front"}     # never her front, except as a silhouette
    if look == "silhouette":
        shots = {k: v for k, v in shots.items() if k == "front"}
    if wanted:
        shots = {k: v for k, v in shots.items() if k in wanted}
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{cid}-{pose}.blend"))
    os.makedirs(out_dir, exist_ok=True)
    studio(silhouette=(look == "silhouette"))
    if look == "stone":
        stone_look(cid)
    elif look == "silhouette":
        silhouette_look()
    for shot, (yaw, height, what, size, lens) in shots.items():
        if cid == "teen":
            assert look == "silhouette" or 90 < (yaw % 360) < 270, "the teen is framed from behind only"
        if "@" in what:      # placed as the film camera (framing `place`), then aimed at `target` with a long lens
            target, place = what.split("@")
            pc, pr = frame_of(cid, place)
            cam, d = camera(f"sheet_cam_{shot}", yaw, height, pc, pr, size, lens)
            centre, radius = frame_of(cid, target)
            look_at(cam, centre)
            cam.data.lens = 18.0 * (cam.location - centre).length / (radius * 1.1)
            print("LENS", shot, round(cam.data.lens, 1))
        else:
            centre, radius = frame_of(cid, what)
            _, d = camera(f"sheet_cam_{shot}", yaw, height, centre, radius, size, lens)
        if look != "silhouette":
            lights_for(centre, d, radius)
        for o in bpy.data.objects:                                   # seen from the side, a door frame would stand before its person
            if o.get("cast_prop") and cid == "mother":
                o.hide_render = shot == "side"
        path = os.path.join(out_dir, f"{cid}-{pose}-{look}-{shot}.png")
        bpy.context.scene.render.filepath = path
        if os.environ.get("SHEET_DRY"):          # a check of the set-up without rendering (outside the lock)
            cam = bpy.context.scene.camera
            print("DRY", shot, tuple(round(c, 2) for c in cam.location), "lens", round(cam.data.lens, 1),
                  "centre", tuple(round(c, 2) for c in centre), "r", round(radius, 2))
            continue
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path)


if __name__ == "__main__":
    main()

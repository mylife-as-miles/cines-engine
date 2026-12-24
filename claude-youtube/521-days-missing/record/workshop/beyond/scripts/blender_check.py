# Import a Beyond Engine GLB into Blender (bpy module), print an import check
# and optionally render one small preview of the character standing.
# Usage: python -I blender_check.py <file.glb> [preview.png]
import json
import math
import sys

import bpy
from mathutils import Vector

path = sys.argv[1]
preview = sys.argv[2] if len(sys.argv) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
scene = bpy.context.scene
depsgraph = bpy.context.evaluated_depsgraph_get()

report = {"file": path, "blender": bpy.app.version_string, "objects": [], "armatures": [], "actions": []}
lo = Vector((1e9, 1e9, 1e9))
hi = Vector((-1e9, -1e9, -1e9))
body = None
for obj in scene.objects:
    row = {"name": obj.name, "type": obj.type, "parent": obj.parent.name if obj.parent else None}
    if obj.type == "MESH" and obj.parent is None:
        row["helper"] = "importer bone display shape, excluded"
        obj.hide_render = True
        report["objects"].append(row)
        continue
    if obj.type == "MESH":
        me = obj.data
        row["vertices"] = len(me.vertices)
        row["faces"] = len(me.polygons)
        row["materials"] = [m.name for m in me.materials if m]
        row["shape_keys"] = len(me.shape_keys.key_blocks) - 1 if me.shape_keys else 0
        if me.shape_keys:
            row["shape_key_sample"] = [k.name for k in me.shape_keys.key_blocks[1:8]]
        row["skinned"] = any(m.type == "ARMATURE" for m in obj.modifiers)
        row["hidden"] = obj.hide_get() or obj.hide_render
        ev = obj.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        mw = obj.matrix_world
        olo = Vector((1e9, 1e9, 1e9))
        ohi = Vector((-1e9, -1e9, -1e9))
        for v in mesh.vertices:
            p = mw @ v.co
            for i in range(3):
                olo[i] = min(olo[i], p[i])
                ohi[i] = max(ohi[i], p[i])
        ev.to_mesh_clear()
        if len(me.vertices):
            row["bbox_min"] = [round(x, 4) for x in olo]
            row["bbox_max"] = [round(x, 4) for x in ohi]
            row["height_m"] = round(ohi.z - olo.z, 4)
            for i in range(3):
                lo[i] = min(lo[i], olo[i])
                hi[i] = max(hi[i], ohi[i])
            if body is None or len(me.vertices) > len(body.data.vertices):
                body = obj
    elif obj.type == "ARMATURE":
        bones = obj.data.bones
        report["armatures"].append({"name": obj.name, "bones": len(bones),
                                    "roots": [b.name for b in bones if not b.parent][:5],
                                    "sample": [b.name for b in bones][:12]})
        row["bones"] = len(bones)
    report["objects"].append(row)

# Put the soles on z=0: move every top-level object (the import root) down by the lowest
# rendered vertex, then measure again to verify.
def bbox():
    dg = bpy.context.evaluated_depsgraph_get()
    a = Vector((1e9, 1e9, 1e9))
    b = Vector((-1e9, -1e9, -1e9))
    for o in scene.objects:
        if o.type != "MESH" or o.parent is None or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        mw = o.matrix_world
        for v in m.vertices:
            q = mw @ v.co
            for i in range(3):
                a[i] = min(a[i], q[i])
                b[i] = max(b[i], q[i])
        ev.to_mesh_clear()
    return a, b

report["raw_lowest_z"] = round(lo.z, 4)
shift = -lo.z
for o in scene.objects:
    if o.parent is None and not (o.type == "MESH" and o.hide_render):
        o.location.z += shift
bpy.context.view_layer.update()
lo, hi = bbox()
report["after_ground_shift"] = {"shift_m": round(shift, 4), "soles_z": round(lo.z, 4), "top_z": round(hi.z, 4)}

# Alpha / hair material detail.
alpha = []
for o in scene.objects:
    if o.type != "MESH" or o.hide_render:
        continue
    for m in o.data.materials:
        if not m or not m.use_nodes:
            continue
        nodes = m.node_tree.nodes
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        alpha_linked = bool(bsdf and bsdf.inputs["Alpha"].is_linked)
        alpha_value = round(bsdf.inputs["Alpha"].default_value, 3) if bsdf else None
        if not alpha_linked and (alpha_value is None or alpha_value >= 1):
            continue
        imgs = [n.image for n in nodes if n.type == "TEX_IMAGE" and n.image]
        alpha.append({"object": o.name, "material": m.name,
                      "render_method": getattr(m, "surface_render_method", None),
                      "alpha_linked": alpha_linked, "alpha_value": alpha_value,
                      "vertex_color_node": any(n.type in ("VERTEX_COLOR", "ATTRIBUTE") for n in nodes),
                      "images": [{"name": i.name, "size": list(i.size), "channels": i.channels,
                                  "alpha_mode": i.alpha_mode} for i in imgs]})
report["alpha_materials"] = alpha

report["actions"] = [{"name": a.name, "frames": [round(f, 2) for f in a.frame_range]} for a in bpy.data.actions]
report["materials"] = sorted(m.name for m in bpy.data.materials)
report["images"] = len(bpy.data.images)
report["mesh_count"] = sum(1 for o in scene.objects if o.type == "MESH")
report["total_vertices"] = sum(o.get("vertices", 0) for o in report["objects"] if "helper" not in o)
report["overall_bbox_min_after_shift"] = [round(x, 4) for x in lo]
report["overall_bbox_max_after_shift"] = [round(x, 4) for x in hi]
report["overall_height_m"] = round(hi.z - lo.z, 4)
report["largest_mesh"] = body.name if body else None
print("IMPORT_CHECK " + json.dumps(report, indent=1))

if preview:
    center = (lo + hi) / 2
    height = hi.z - lo.z
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    dist = height * 2.8
    # Front three-quarter view from the character's front-left (glTF +Z forward -> Blender -Y).
    ang = math.radians(-30)
    front = Vector((0, -1, 0))
    direction = Vector((front.x * math.cos(ang) - front.y * math.sin(ang), front.x * math.sin(ang) + front.y * math.cos(ang), 0))
    cam.location = Vector((center.x, center.y, center.z + height * 0.05)) + direction * dist
    look = Vector((center.x, center.y, center.z)) - cam.location
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    for name, energy, rot in (("key", 3.5, (50, 0, -40)), ("fill", 1.2, (60, 0, 60)), ("rim", 2.5, (70, 0, 170))):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo_ = bpy.data.objects.new(name, ld)
        lo_.rotation_euler = [math.radians(a) for a in rot]
        scene.collection.objects.link(lo_)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.21, 0.23, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.world = world
    # Ground plane for contact.
    bpy.ops.mesh.primitive_plane_add(size=6, location=(center.x, center.y, 0.0))
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 540, 100
    r.film_transparent = False
    r.image_settings.file_format = "PNG"
    r.filepath = preview
    scene.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        scene.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)
    print("RENDERED " + preview)

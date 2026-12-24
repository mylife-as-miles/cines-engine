import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    if o.type != "MESH" or "hair" not in o.name.lower():
        continue
    print("OBJ", o.name, len(o.data.vertices), "polys", len(o.data.polygons), "mods", [m.type for m in o.modifiers], "uv", [u.name for u in o.data.uv_layers], "attrs", [a.name for a in o.data.attributes][:12])
    for m in o.data.materials:
        print(" MAT", m.name, "blend", getattr(m, "blend_method", None), "surface_render_method", getattr(m, "surface_render_method", None))
        for n in m.node_tree.nodes:
            ins = []
            for i in n.inputs:
                if i.is_linked:
                    ins.append(f"{i.name}<-{i.links[0].from_node.name}.{i.links[0].from_socket.name}")
                elif hasattr(i, "default_value") and i.name in ("Base Color","Roughness","Alpha","Specular IOR Level","Coat Weight","Sheen Weight","Metallic","Strength","Fac","Color1","Color2"):
                    try: ins.append(f"{i.name}={tuple(i.default_value) if hasattr(i.default_value,'__len__') else round(i.default_value,3)}")
                    except Exception: pass
            extra = ""
            if n.type == "TEX_IMAGE" and n.image:
                extra = f" img={n.image.name} {n.image.size[:]} cs={n.image.colorspace_settings.name} packed={bool(n.image.packed_file)} path={n.image.filepath}"
            if n.type == "MIX":
                extra = f" dtype={n.data_type} blend={n.blend_type}"
            print("   N", n.type, n.name, extra, ins)

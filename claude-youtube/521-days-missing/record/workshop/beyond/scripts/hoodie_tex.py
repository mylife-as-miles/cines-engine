import sys, os, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
out = sys.argv[-1]
ob = bpy.data.objects["teen_Washed_hoodie"]
for slot in ob.material_slots:
    m = slot.material
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            im = n.image
            links = [l.to_socket.name + "@" + l.to_node.name for l in m.node_tree.links if l.from_node == n]
            print(m.name, n.name, im.name, im.size[:], im.packed_file is not None, links)
            p = os.path.join(out, f"{m.name}-{n.name}.png".replace(" ", "_"))
            im2 = im.copy(); im2.filepath_raw = p; im2.file_format = "PNG"
            try:
                im2.save(filepath=p)
            except Exception as e:
                print("save fail", e)

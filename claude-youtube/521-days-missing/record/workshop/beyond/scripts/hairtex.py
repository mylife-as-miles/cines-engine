import sys, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
out = sys.argv[-1]
o = [x for x in bpy.data.objects if x.name.endswith("_Baked_hair_cards")][0]
m = o.data.materials[0]
for n in m.node_tree.nodes:
    if n.type == "TEX_IMAGE":
        im = n.image
        px = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)
        a = px[..., 3]
        rgb = px[..., :3]
        on = a > 0.3
        print(n.name, im.name, "alpha>0.3 frac", on.mean().round(3), "rgb mean on", rgb[on].mean(0).round(3), "p5/p50/p95 lum", np.percentile(rgb[on].mean(1), [5,50,95]).round(3))
        im2 = im.copy(); im2.filepath_raw = f"{out}-{n.name.replace(' ','_')}.png"; im2.file_format = "PNG"; im2.save()
attr = o.data.attributes["Color"]
print("Color attr domain", attr.domain, attr.data_type)
c = np.array([d.color[:] for d in attr.data])
print("vcol rgb mean", c[:, :3].mean(0).round(3), "p5/50/95 lum", np.percentile(c[:, :3].mean(1), [5, 50, 95]).round(3), "alpha p5/50/95", np.percentile(c[:, 3], [5, 50, 95]).round(3), "min", c[:, 3].min().round(3))

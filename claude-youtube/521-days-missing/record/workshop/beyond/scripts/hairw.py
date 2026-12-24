import sys, bpy, numpy as np, collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.endswith("_Baked_hair_cards"):
        names = {g.index: g.name for g in o.vertex_groups}
        cnt = collections.Counter(); tot = collections.Counter()
        for v in o.data.vertices:
            gs = sorted(((g.weight, names[g.group]) for g in v.groups), reverse=True)
            if gs: cnt[gs[0][1]] += 1
            for w, n in gs: tot[n] += w
        print(o.name, "parent", o.parent.name if o.parent else None, o.parent_type, o.parent_bone, "mods", [(m.type, getattr(m, 'object', None) and m.object.name) for m in o.modifiers])
        print("  dominant", cnt.most_common(12))
        print("  total", [(k, round(v)) for k, v in tot.most_common(12)])

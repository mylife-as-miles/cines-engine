import bpy,sys
for c in ("agent_b","agent_c","mother"):
    with bpy.data.libraries.load(f"/home/user/BeyondEngine/Projects/521-cast/{c}-stand.blend",link=False) as (a,b): b.objects=list(a.objects)
    for o in b.objects:
        if o and o.type in("MESH","CURVES"): print("OBJ",c,o.name,o.type,len(o.data.vertices) if o.type=="MESH" else "-",[m.type for m in o.modifiers],[s.material.name if s.material else None for s in o.material_slots],[round(x,2) for x in o.dimensions])

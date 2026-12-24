import sys
H="$WORK/ext"
sys.argv=[sys.argv[0],"--"]+sys.argv[sys.argv.index("--")+1:]
exec(compile(open(H+"/sw.py").read(),"sw.py","exec"))
from proj import P
sc.render.resolution_x,sc.render.resolution_y=1920,1080
for n,c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=None,fstop=4); cam["stage_camera"]=n; cam.data.shift_y=c.get("shift_y",0)
    mod.apply_camera(mod.which_camera()); bpy.context.scene.world=bpy.data.worlds.new("w"); mod._pre(bpy.context.scene)
    if not n.endswith("_word"): continue
    for o in sc.objects: o.hide_viewport=o.hide_render or "halo" in o.name
    bpy.context.view_layer.update()
    letters=[o for o in bpy.data.objects if o.name.startswith("word_") and o.type=="MESH" and not o.hide_render]
    dg=bpy.context.evaluated_depsgraph_get(); eye=cam.matrix_world.translation; X,Y=[],[]; hit={}; tot=cr=0
    for o in letters:
        ps=[P(cam,o.matrix_world@v.co) for v in o.data.vertices]; X+=[p[0] for p in ps]; Y+=[p[1] for p in ps]
        for f in o.data.polygons:
            w=o.matrix_world@f.center
            if (o.matrix_world.to_3x3()@f.normal).dot(eye-w)<=0: continue
            d=w-eye; h=sc.ray_cast(dg,eye,d.normalized(),distance=d.length-.004); tot+=1
            if h[0] and not h[4].name.startswith("word_"): cr+=1; hit[h[4].name]=hit.get(h[4].name,0)+1
    print("WORD %s letters %d x %.1f-%.1f y %.1f-%.1f covered %d/%d %s"%(n,len(letters),min(X),max(X),min(Y),max(Y),cr,tot,hit),flush=True)
bad=[(m.name,l.from_node.name,l.to_node.name) for m in list(bpy.data.materials)+list(bpy.data.worlds) if m.node_tree for l in m.node_tree.links if not l.is_valid]
print("invalid links",bad[:10]); import resource; print("maxrss GB %.2f"%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)); print("CHECK DONE")

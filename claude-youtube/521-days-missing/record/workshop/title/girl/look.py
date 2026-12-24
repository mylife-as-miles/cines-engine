"""look.py <pose> <out.png> <cam x,y,z> <aim x,y,z> <lens> : the figure alone in a plain grey light, from behind only."""
import bpy, sys, math, fcntl
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
from mathutils import Vector
import cast_link
jobs=[a.split("|") for a in sys.argv[1:]]
lock=open("/tmp/cines_render.lock","w"); fcntl.flock(lock, fcntl.LOCK_EX)
pose=None
for pz,out,cam,aim,lens in jobs:
    if pz!=pose:
        bpy.ops.wm.read_factory_settings(use_empty=True); who=cast_link.place("teen",pz); pose=pz
        sc=bpy.context.scene
        w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.5,.52,.56,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.7
        bpy.ops.mesh.primitive_plane_add(size=6)
        l=bpy.data.lights.new("k","AREA"); l.energy=60; l.size=1.2; lo=bpy.data.objects.new("k",l); sc.collection.objects.link(lo); lo.location=(-1.6,1.4,2.2)
        lo.rotation_euler=(Vector((0,0,.5))-lo.location).to_track_quat("-Z","Y").to_euler()
    C=Vector([float(v) for v in cam.split(",")]); A=Vector([float(v) for v in aim.split(",")])
    print("off front", cast_link.check_teen(who, C))
    c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); co.location=C; co.rotation_euler=(A-C).to_track_quat("-Z","Y").to_euler(); c.lens=float(lens); c.clip_start=0.02; sc.camera=co
    sc.render.engine="CYCLES"; sc.cycles.device="CPU"; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x, sc.render.resolution_y=640,360; sc.render.threads_mode="FIXED"; sc.render.threads=4
    sc.view_settings.view_transform="AgX"; sc.render.filepath=out; bpy.ops.render.render(write_still=True)

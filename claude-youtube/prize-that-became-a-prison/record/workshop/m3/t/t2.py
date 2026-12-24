import bpy, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "blend", "s", "x.blend"))
for i in bpy.data.images:
    a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a)
    print("reopen", i.name, i.source, i.filepath, bpy.path.abspath(i.filepath), os.path.exists(bpy.path.abspath(i.filepath)), tuple(i.size), i.has_data, a[:4], i.colorspace_settings.name, i.packed_file)

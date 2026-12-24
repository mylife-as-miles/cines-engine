import bpy, os, hashlib, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
# a generated packed image (like people.py's atlas) and a float one
im = bpy.data.images.new("gen8", 64, 32, alpha=False)
px = np.random.rand(64*32*4).astype(np.float32); px[3::4]=1
im.pixels.foreach_set(px); im.pack()
imf = bpy.data.images.new("genf", 16, 16, alpha=False, float_buffer=True, is_data=True)
imf.pixels.foreach_set(np.full(16*16*4, 3.5, np.float32)); imf.pack()
m = bpy.data.materials.new("m"); m.use_nodes=True
for i in (im, imf):
    n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = i
print("packed", [(i.name, i.packed_file.size, bytes(i.packed_file.data[:4]), i.file_format, i.source) for i in (im, imf)])
# intercept
orig = bpy.ops.render
class Shim:
    def __getattr__(self, k):
        if k == "render":
            def f(*a, **kw):
                print("INTERCEPTED", a, kw); raise KeyboardInterrupt
            return f
        return getattr(orig, k)
bpy.ops.render = Shim()
try:
    bpy.ops.render.render(write_still=True)
except KeyboardInterrupt:
    print("caught")
bpy.ops.render = orig
os.makedirs(os.path.join(D, "tex"), exist_ok=True); os.makedirs(os.path.join(D, "blend", "s"), exist_ok=True)
for i in (im, imf):
    data = bytes(i.packed_file.data)
    ext = ".png" if data[:4] == b"\x89PNG" else ".exr" if data[:4] == b"v/1\x01" else ".bin"
    name = hashlib.sha256(data).hexdigest()[:16] + ext
    open(os.path.join(D, "tex", name), "wb").write(data)
    before = tuple(i.size)
    i.unpack(method="REMOVE")
    i.source = "FILE"
    i.filepath = "//../../tex/" + name
    print("after unpack", i.name, i.packed_file, i.source, i.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blend", "s", "x.blend"), compress=True)

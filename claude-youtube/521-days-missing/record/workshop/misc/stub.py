import sys, types, math
import numpy as np
for n in ("bpy", "bmesh"):
    sys.modules[n] = types.ModuleType(n)
mu = types.ModuleType("mathutils")
class Vector:
    def __init__(self, v): self.v = np.array(v, float)
    x = property(lambda s: s.v[0]); y = property(lambda s: s.v[1]); z = property(lambda s: s.v[2])
    def normalized(self): return Vector(self.v / np.linalg.norm(self.v))
    def __sub__(self, o): return Vector(self.v - o.v)
    def dot(self, o): return float(self.v @ o.v)
mu.Vector = Vector; mu.Matrix = object
sys.modules["mathutils"] = mu
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")

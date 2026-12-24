"""Project world points into a stage camera (track-to, sensor 36 mm wide). Usage: proj.py cam x,y,z ..."""
import math, sys
def norm(v):
    l = math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def project(cam, p, W=1280, H=720):
    loc, aim, lens = cam["loc"], cam["aim"], cam["lens"]
    f = norm(tuple(a-b for a, b in zip(aim, loc)))
    r = norm(cross(f, (0, 0, 1)))
    u = cross(r, f)
    d = tuple(a-b for a, b in zip(p, loc))
    z = dot(d, f)
    if z <= 0: return None
    k = lens/36*W
    return (W/2 + k*dot(d, r)/z, H/2 - k*dot(d, u)/z, z)
if __name__ == "__main__":
    import importlib.util, ast
    src = open(sys.argv[1]).read()
    tree = ast.parse(src)
    cams = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "CAMERAS":
            cams = eval(compile(ast.Expression(node.value), "c", "eval"))
    cam = cams[sys.argv[2]]
    for s in sys.argv[3:]:
        name, xyz = s.split("=") if "=" in s else (s, s)
        p = tuple(float(v) for v in xyz.split(","))
        q = project(cam, p)
        print(f"{name:>14}: " + ("behind" if q is None else f"px=({q[0]:.0f},{q[1]:.0f}) dist={q[2]:.2f}" + ("" if 0 <= q[0] <= 1280 and 0 <= q[1] <= 720 else "  OFF")))

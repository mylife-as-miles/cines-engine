"""Project world points into a track-to camera (sensor 36 mm wide, 16:9), print pixel coords at 1280x720."""
import math, sys, json
def norm(v):
    l = math.sqrt(sum(c*c for c in v)); return [c/l for c in v]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def proj(cam, p, W=1280, H=720):
    loc, aim, lens = cam["loc"], cam["aim"], cam["lens"]
    f = norm([a-b for a,b in zip(aim, loc)])
    r = norm(cross(f, [0,0,1])); u = cross(r, f)
    d = [a-b for a,b in zip(p, loc)]
    z = dot(d, f)
    if z <= 0: return None
    x = dot(d, r)/z * lens/36.0   # fraction of sensor width
    y = dot(d, u)/z * lens/36.0
    return (round(W/2 + x*W), round(H/2 - y*W), round(z, 2))
if __name__ == "__main__":
    cams = json.loads(sys.argv[1]); pts = json.loads(sys.argv[2])
    for cn, cam in cams.items():
        print(cn)
        for n, p in pts.items():
            print(f"   {n:14s} {proj(cam, p)}")

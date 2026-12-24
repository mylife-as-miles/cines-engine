"""Crop Natural Earth GeoJSON to a bbox: keep features whose bbox intersects it (geometry unchanged)."""
import json, sys
src, dst = sys.argv[1], sys.argv[2]
W, S_, E, N = -122.0, 40.0, -108.0, 47.0
def pts(g):
    c = g["coordinates"]
    def walk(x):
        if not x: return
        if isinstance(x[0], (int, float)): yield x
        else:
            for y in x: yield from walk(y)
    return walk(c)
d = json.load(open(src))
keep = []
for f in d["features"]:
    g = f.get("geometry")
    if not g: continue
    xs = []; ys = []
    for p in pts(g): xs.append(p[0]); ys.append(p[1])
    if not xs: continue
    if max(xs) >= W and min(xs) <= E and max(ys) >= S_ and min(ys) <= N:
        keep.append(f)
d["features"] = keep
json.dump(d, open(dst, "w"), separators=(",", ":"))
print(dst, len(keep))

"""Two shots, one camera: both moves of one ride with a common base zoom.
python pairride.py STAGE CAM FRAMES1,FRAMES2 'JSON base (hold, depth, wall ...)' ARC,DOLLY,OWN [...]     OWN: where in the whole ride the picture's own frame stands (0..1)"""
import sys, json
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools"); import dolly
from pathlib import Path
st, cam, nn, base = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], json.loads(sys.argv[4]); n1, n2 = nn; N = n1 + n2 - 1
z, meta = dolly.load(Path("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages") / st, cam)
for A, D, m0 in (tuple(map(float, x.split(","))) for x in sys.argv[5:]):
    c = N * m0
    a = {**base, "arc": round(A * (n1 - 1) / N, 3), "dolly": round(D * (n1 - 1) / N, 2), "mid": round(c / (n1 - 1), 4)}
    b = {**base, "arc": round(A * (n2 - 1) / N, 3), "dolly": round(D * (n2 - 1) / N, 2), "mid": round((c - n1) / (n2 - 1), 4)}
    Z = []
    for m in (a, b): d = object.__new__(dolly.Dolly); W = d.place(z, meta, m); Z.append(d.cover(W))
    f = round((max(Z) - 1) * 100 + .05, 2); a["frame"] = b["frame"] = f; print("ride", A, D, m0, "covers", [round(x, 4) for x in Z]); print(json.dumps(a)); print(json.dumps(b))

import math, importlib.util, sys
spec = importlib.util.spec_from_file_location("lc", "lampcalc.py")
src = open("lampcalc.py").read().split("BAGS = ")[0]
ns = {}
exec(src, ns)
BAGS = {"shoulder": (-0.375, 0.195), "satchel": (-0.06, 0.02), "tote": (0.255, -0.155)}
cam, aim = (-0.62, -1.10, 0.48), (-0.05, 0.02, 0.13)
for half in (45.0, 48.0):
    ns["HALF"] = math.radians(half)
    for m in [(-0.75, -0.42, -57.0), (-0.72, -0.36, -60.0), (-0.72, -0.40, -55.0), (-0.70, -0.42, -52.0), (-0.74, -0.30, -62.0), (-0.68, -0.45, -50.0)]:
        for k in (1.8,):
            print(f"half {half}: ", end="")
            ns["report"]("c", cam, aim, 35, BAGS, m, k)

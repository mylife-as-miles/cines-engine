import sys, json; sys.path.insert(0, "$WORK/agents/look")
import pv; from prop1 import P1
T = []; ids = sys.argv[2:] or list(P1)
for i in ids:
    im, u = pv.plate(i); g0, b0 = pv.film(im, pv.E[i]["source"].get("tone"), u); g1, b1 = pv.film(im, P1[i], u)
    print(f"{i} plate {pv.num(im[..., ::-1].copy())}\n          now   {pv.num(g0)}\n          new   {pv.num(g1)}", flush=True); T += [pv.lab(b0, 400, i + " now"), pv.lab(b1, 400, "new")]
pv.sheet(sys.argv[1], T, 4)

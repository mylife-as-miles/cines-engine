from r6 import *
now = pv.TON["v2-09-01"]; new = {"ev": -0.45, "out": -0.75, "pools": [{"xy": [0.5, 0.5], "r": [0.36, 0.44], "soft": 1.4}], "sat": 0.86, "keep": 0.0, "tint": [0.73, 0.98, 1.72], "gamma": 1.06}; json.dump(new, open(O + "t9.json", "w"))
pv.sheet(O + "Q.jpg", [clip("09-01 start", O + "q0.png", new), clip("09-01 end", O + "q1.png", new)], 2)

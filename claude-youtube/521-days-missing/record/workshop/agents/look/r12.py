from r6 import *
t = pv.TON["v2-07-07"]
t2 = {**t, "ev": .46, "out": -.8, "pools": [{"xy": [0.5, 0.55], "r": [0.8, 0.15], "soft": 1.8, "ev": 0.98}, t["pools"][1]], "gamma": 1.32, "sat": .88, "tint": [0.83, 1.07, 1.05]}
json.dump(t2, open(O + "t77.json", "w")); pv.sheet(O + "Q.jpg", [clip("clip new", O + "d0.png", t2, 1280)], 1)

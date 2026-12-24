from r6 import *
t = pv.TON["v2-07-07"]; I = "out/stages/desert_road/color_night_away.png"
t2 = {**t, "ev": .28, "out": -1.15, "pools": [{"xy": [0.5, 0.55], "r": [0.8, 0.15], "soft": 1.8, "ev": 0.85}, t["pools"][1]], "gamma": 1.42}
json.dump(t2, open(O + "t77.json", "w"))
pv.sheet(O + "Q.jpg", [show("picture with film grade (before)", I, t, 1.02), clip("clip now", O + "d0.png", t), clip("clip new", O + "d0.png", t2)], 2)

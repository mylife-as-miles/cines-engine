from run2 import *
C = "out/stages/safe_room/color_night_care.png"
t6 = {"ev": 0.95, "out": 0.6, "pools": [{"xy": [0.45, 0.5], "r": [0.55, 0.55], "soft": 1.6}, {"xy": [0.52, 0.5], "r": [0.1, 0.17], "soft": 1.6, "ev": -0.05}], "sat": 0.86, "tint": [1.03, 1.0, 0.96], "gamma": 0.84}
a = show("08-06 new", C, t6, 1.72, (.63, .49)); json.dump(t6, open(O + "t6.json", "w"))
G = "out/stages/girl_room/"
t7 = {"ev": -0.15, "out": -0.45, "pools": [{"xy": [0.42, 0.5], "r": [0.4, 0.44], "soft": 1.5}, {"xy": [0.865, 0.17], "r": [0.15, 0.2], "soft": 0.8, "ev": 0.0}], "sat": 0.88, "tint": [0.97, 1.0, 1.03], "gamma": 1.04}; json.dump(t7, open(O + "t7.json", "w"))
b = show("02-07 day", G + "color_doorway_dawn_packed_day.png", t7, 1.03, (.48, .5))
c = show("02-08 dust", G + "color_console_dawn_dust.png", pv.TON["v2-02-08"], 1.02)
d = show("02-08 before", G + "color_console_dawn.png", pv.TON["v2-02-08"], 1.02)
pv.sheet(O + "M.jpg", [a, b, d, c], 2)

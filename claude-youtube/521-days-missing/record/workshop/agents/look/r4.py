from run2 import *
C = "out/stages/safe_room/color_night_care.png"; G = "out/stages/girl_room/"
t6 = {"ev": 0.75, "out": 0.6, "pools": [{"xy": [0.45, 0.5], "r": [0.55, 0.55], "soft": 1.6}, {"xy": [0.51, 0.46], "r": [0.24, 0.28], "soft": 1.8, "ev": -0.25}], "sat": 0.8, "tint": [1.03, 0.99, 0.985], "gamma": 0.78}; json.dump(t6, open(O + "t6.json", "w"))
a = show("08-06 new", C, t6, 1.72, (.63, .49)); c = show("02-08 dust", G + "color_console_dawn_dust.png", pv.TON["v2-02-08"], 1.02)
B = "out/stages/basement_room/color_play_night_s_"
t1 = {"ev": 1.5, "out": -0.75, "pools": [{"xy": [0.46, 0.80], "r": [0.36, 0.26], "soft": 1.6}, {"xy": [0.565, 0.09], "r": [0.12, 0.12], "soft": 1.5, "ev": 0.0}], "sat": 0.8, "keep": 1.0, "gamma": 1.08}; json.dump(t1, open(O + "t1.json", "w"))
d = show("01-02 green", B + "teal.png", t1, 1.02); e = show("01-02 violet", B + "violet.png", t1, 1.05)
pv.sheet(O + "M.jpg", [a, c, d, e], 2)

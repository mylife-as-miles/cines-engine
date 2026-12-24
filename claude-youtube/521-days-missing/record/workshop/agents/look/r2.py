from run2 import *
t8 = {"ev": 0.7, "out": 0.25, "pools": [{"xy": [0.5, 0.3], "r": [1.1, 0.075], "soft": 1.5, "ev": 0.65}, {"xy": [0.79, 0.4], "r": [0.1, 0.085], "soft": 1.4, "ev": 0.75}], "sat": 0.86, "tint": [0.98, 1.0, 1.03], "gamma": 1.0}
D = "out/stages/desert_road/color_late_stop"
T = [show("08-08 now", D + ".png", pv.TON["v2-08-08"], 1.03), show("08-08 rest", D + "_dark.png", t8, 1.03), show("08-08 red", D + "_dark_red.png", t8, 1.03), show("08-08 blue", D + "_dark_blue.png", t8, 1.03)]
pv.sheet(O + "L.jpg", T, 2)
t6 = {"ev": 0.95, "out": 0.5, "pools": [{"xy": [0.52, 0.5], "r": [0.5, 0.55], "soft": 1.6}], "sat": 0.92, "tint": [1.05, 1.0, 0.93], "gamma": 0.86}
C = "out/stages/safe_room/color_night_care.png"
T = [show("08-06 now", "out/stages/safe_room/color_night.png", pv.TON["v2-08-06"], 1.02), show("08-06 new", C, t6, 1.7, (.612, .50))]; pv.sheet(O + "H.jpg", T, 2)

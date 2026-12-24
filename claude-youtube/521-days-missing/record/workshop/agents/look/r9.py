from run2 import *
A3 = "out/stages/house_exterior/color_approach_afternoon.png"; A4 = "out/stages/house_exterior/color_door_afternoon.png"
t3 = {"ev": -0.2, "out": 0.1, "pools": [{"xy": [0.6, 0.55], "r": [0.45, 0.4], "soft": 1.5}, {"xy": [0.35, 0.08], "r": [1.1, 0.3], "soft": 1.5, "ev": -0.85}], "sat": 0.74, "tint": [1.04, 1.0, 0.95], "gamma": 1.14}
t4 = {"ev": -0.18, "out": 0.2, "pools": [{"xy": [0.5, 0.55], "r": [0.42, 0.42], "soft": 1.4}], "sat": 0.83, "gamma": 1.12}
json.dump({"v2-08-03": t3, "v2-08-04": t4}, open(O + "t34.json", "w")); pv.sheet(O + "Q.jpg", [show("08-03", A3, t3, 1.02), show("08-04", A4, t4, 1.02)], 2)

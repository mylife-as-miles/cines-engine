from run2 import *
A3 = "out/stages/house_exterior/color_approach_afternoon.png"; A4 = "out/stages/house_exterior/color_door_afternoon.png"
t3 = {"ev": -0.12, "out": 0.25, "pools": [{"xy": [0.5, 0.55], "r": [0.42, 0.42], "soft": 1.5}], "sat": 0.9, "gamma": 1.08}; t4 = {"ev": -0.1, "out": 0.35, "pools": [{"xy": [0.5, 0.55], "r": [0.42, 0.42], "soft": 1.4}], "sat": 0.9, "gamma": 1.06}
pv.sheet(O + "Q.jpg", [show("08-03 first tone", A3, pv.TON.get("v2-08-03"), 1.02), show("08-04 set", A4, pv.TON["v2-08-04"], 1.02), show("08-03 deeper", A3, t3, 1.02), show("08-04 deeper", A4, t4, 1.02)], 2)

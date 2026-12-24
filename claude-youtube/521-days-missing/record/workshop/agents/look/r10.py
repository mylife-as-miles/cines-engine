from run2 import *
V = "out/stages/lake_town/color_vigil_night_still.png"; t = pv.TON["v2-04-05"]; t2 = {**t, "gamma": 1.42, "pools": t["pools"]}
pv.sheet(O + "Q.jpg", [show("04-05 lighter figures", V, t, 1.02), show("and gamma 1.42", V, t2, 1.02)], 2); json.dump(t2, open(O + "t45.json", "w"))
a = cv2.imread(O + "van0.png"); b = a[340:470, 1200:1470]; cv2.imwrite(O + "van1.jpg", cv2.resize(b, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), [1, 92])
lab = cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
for n, (x0, y0, x1, y1) in {"van rear": (1310, 385, 1355, 400), "van rear low": (1315, 408, 1335, 425), "van side": (1230, 395, 1270, 404)}.items(): q = lab[y0:y1, x0:x1].reshape(-1, 3).mean(0); print(n, "L %.0f a %+.1f b %+.1f" % tuple(q))

import sys, json; sys.path.insert(0, "tools"); import cv2, numpy as np, tone
G = "$WORK/agents/graphics/"; T = json.load(open("design/edit/tones.json")); print(json.dumps(T["v2-07-10"])); print(json.dumps(T["v2-07-11"]))
im = [cv2.imread(G + f"st/p_v2-07-11_{i:03d}.png")[..., ::-1].copy() for i in (0, 3, 14, 44, 120)]
a = tone.apply(im[0], T["v2-07-10"], 1.0, 86 / 24); b = tone.apply(im[0], T["v2-07-11"]); c = tone.apply(im[1], T["v2-07-11"]); d = tone.apply(im[2], T["v2-07-11"])
Y = np.array([.2126, .7152, .0722]); s = lambda x: (x.reshape(-1, 3).mean(0).round(1), np.percentile(x @ Y, [10, 50, 90, 99]).round(0)); print("07-10's tone:", s(a)); print("07-11's tone:", s(b))
e = tone.apply(im[3], T["v2-07-11"]); f = tone.apply(im[4], T["v2-07-11"]); cv2.imwrite(G + "st/t1011.jpg", cv2.resize(np.vstack([np.hstack([a, b]), np.hstack([c, d]), np.hstack([e, f])]), (1590, 1341), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 92])

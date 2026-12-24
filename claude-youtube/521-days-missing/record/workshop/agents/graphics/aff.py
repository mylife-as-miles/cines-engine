import sys; G = "$WORK/agents/graphics/"; sys.path.insert(0, G); import fr, cv2, numpy as np
g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
def aff(a, b):
    M = np.eye(2, 3, dtype=np.float32); m = np.zeros(a.shape[:2], np.uint8); m[60:480, 60:900] = 1
    c, M = cv2.findTransformECC(g(a), g(b), M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 200, 1e-7), m, 5); p = M @ np.array([480, 270, 1.]); return f"scale {np.sqrt(abs(np.linalg.det(M[:, :2]))):.4f}, centre moves {p[0] - 480:+.2f} {p[1] - 270:+.2f} px (of 960), fit {c:.4f}"
sm = lambda a: cv2.resize(a, (960, 540), interpolation=cv2.INTER_AREA)
last = [sm(x) for x in fr.frames("out/film/shots/v2-07-10.mp4", 82, 86)]; o = [sm(x) for x in fr.frames(G + "old/v2-07-11.mp4", 0, 5)]; n = [cv2.imread(G + f"st/p_v2-07-11_{i:03d}.png")[..., ::-1].copy() for i in range(4)]
print("07-10 as filmed: 83>84", aff(last[1], last[2]), "\n                 84>85", aff(last[2], last[3])); 
for nme, q in (("old clip", o), ("new code", n)):
    for i in range(3): print(nme, f"{i}>{i + 1}", aff(q[i], q[i + 1]))
print("old 0 against new 0", aff(o[0], n[0]), "\nold 1 against new 1", aff(o[1], n[1]))

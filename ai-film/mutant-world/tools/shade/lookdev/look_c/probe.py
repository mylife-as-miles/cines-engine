"""probe.py f x,y x,y ...  (full-res coords) -> smoothed original Lab at those points + a marked sheet"""
import sys, cv2, numpy as np
f = int(sys.argv[1])
rgb = cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png')[..., ::-1].copy()
hr = cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA)
sm = cv2.bilateralFilter(cv2.bilateralFilter(hr, 5, 24, 3), 5, 24, 3)
lab = cv2.cvtColor(sm.astype(np.float32) / 255, cv2.COLOR_RGB2Lab)
vis = cv2.resize(rgb[..., ::-1].copy(), (960, 540))
for k, p in enumerate(sys.argv[2:]):
    x, y = map(int, p.split(','))
    L, a, b = lab[y // 2, x // 2]
    C = np.hypot(a, b)
    print(f, k, x, y, 'L%.0f a%.0f b%.0f C%.0f h%.0f s%.2f' % (L, a, b, C, np.degrees(np.arctan2(b, a)) % 360, C / (L + 10)))
    cv2.circle(vis, (x // 2, y // 2), 6, (0, 255, 0), 2)
    cv2.putText(vis, str(k), (x // 2 + 8, y // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
cv2.imwrite(f'/dev/shm/mw/look_c/probe_{f}.jpg', vis)

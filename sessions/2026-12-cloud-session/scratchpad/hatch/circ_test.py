import numpy as np, cv2
S = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad'
for f in [270, 320, 400, 480, 560, 600]:
    g = cv2.imread(f'{S}/cel/or_{f}.png', 0)
    small = cv2.resize(g, (960, 540), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(small, (0, 0), 2)
    c = cv2.HoughCircles(sm, cv2.HOUGH_GRADIENT, dp=1.5, minDist=200, param1=80, param2=40, minRadius=60, maxRadius=260)
    print(f, None if c is None else (c[0][:3] * 2).round().tolist())

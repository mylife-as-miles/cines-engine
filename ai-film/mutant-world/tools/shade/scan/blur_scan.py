"""Per-frame sharpness scan of the master: where the AI blur is worst.
Writes frame, laplacian variance (960x540 luma), share of the frame that is
'mush' (mid-tone, low gradient, not flat sky), and the frame log's moment."""
import av, numpy as np, cv2, csv, sys
M, LOG, OUT = sys.argv[1:4]
moments = {int(r[0]): r[2] for r in list(csv.reader(open(LOG, encoding='utf-8-sig')))[1:]}
c = av.open(M); s = c.streams.video[0]; s.thread_type = 'AUTO'
w = csv.writer(open(OUT, 'w')); w.writerow(['frame', 'lapvar', 'mush', 'moment'])
for i, f in enumerate(c.decode(s)):
    y = f.to_ndarray(format='gray')
    y = cv2.resize(y, (960, 540), interpolation=cv2.INTER_AREA).astype(np.float32)
    lap = cv2.Laplacian(y, cv2.CV_32F)
    gx = cv2.Sobel(y, cv2.CV_32F, 1, 0); gy = cv2.Sobel(y, cv2.CV_32F, 0, 1)
    g = cv2.GaussianBlur(np.sqrt(gx * gx + gy * gy), (0, 0), 6)
    tex = cv2.GaussianBlur(np.abs(lap), (0, 0), 6)
    mid = (y > 40) & (y < 200)
    mush = float(((g > 4) & (tex < 3.0) & mid).mean())  # shading present but no drawn detail
    w.writerow([i, round(float(lap.var()), 1), round(mush, 4), moments.get(i, '')])

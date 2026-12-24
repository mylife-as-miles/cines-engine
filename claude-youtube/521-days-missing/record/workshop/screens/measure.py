import sys, cv2, numpy as np
for f in sys.argv[1:]:
    im = cv2.imread(f, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    h, w = im.shape
    bg = np.median(im, axis=1, keepdims=True)
    m = (im - bg) > 60
    rows = np.where(m.sum(1) > 3)[0]
    # group rows into runs
    runs = []; start = rows[0]; prev = rows[0]
    for r in rows[1:]:
        if r != prev + 1: runs.append((start, prev)); start = r
        prev = r
    runs.append((start, prev))
    print(f.split('/')[-1], w, h, [(a, b, b - a + 1, int(np.where(m[a:b+1].any(0))[0].min()), int(np.where(m[a:b+1].any(0))[0].max())) for a, b in runs])

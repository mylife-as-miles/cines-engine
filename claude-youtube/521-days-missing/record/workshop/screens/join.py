import sys, cv2, numpy as np
# join.py out.jpg a.jpg b.jpg ... [--h 1000]: side by side at one height, a dark gutter between
args = sys.argv[1:]; h = 1000
if '--h' in args: i = args.index('--h'); h = int(args[i + 1]); del args[i:i + 2]
out, ims = args[0], [cv2.imread(f) for f in args[1:]]
ims = [cv2.resize(m, (round(m.shape[1] * h / m.shape[0]), h), interpolation=cv2.INTER_AREA) for m in ims]
g = np.full((h, 24, 3), 48, np.uint8); row = []
for m in ims: row += [m, g]
cv2.imwrite(out, np.hstack(row[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 90])

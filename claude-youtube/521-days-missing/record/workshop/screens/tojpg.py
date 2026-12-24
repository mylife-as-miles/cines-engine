"""tojpg.py a.png [b.png ...] --to DIR: 4:4:4 JPEG q92 (the canvas's own JPEG is 4:2:0 and greys thin amber lines)."""
import sys, os, cv2
a = sys.argv[1:]; i = a.index('--to'); d = a[i + 1]; fs = a[:i]
for f in fs:
    im = cv2.imread(f)
    o = os.path.join(d, os.path.splitext(os.path.basename(f))[0] + '.jpg')
    cv2.imwrite(o, im, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    print('wrote', o)

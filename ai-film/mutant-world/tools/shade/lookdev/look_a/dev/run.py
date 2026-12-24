"""Render frames through the Shader. Usage: run.py OUTDIR f1 f2 ...  (full-size JPG q93)."""
import sys, time, os
sys.path.insert(0, '/dev/shm/mw/look_a'); sys.path.insert(0, '/dev/shm/mw/lib')
import cv2, numpy as np
import shade, frames
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
fr = [int(x) for x in sys.argv[2:]] or [int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
S = shade.Shader()
ts = []
for f in fr:
    pth = f'/dev/shm/mw/test/f_{f:04d}.png'
    if os.path.exists(pth):
        rgb = cv2.imread(pth)[..., ::-1].copy()
    else:
        rgb = frames.read(f, 1)[0]
        os.makedirs('/dev/shm/mw/look_a/src', exist_ok=True)
        cv2.imwrite(f'/dev/shm/mw/look_a/src/f_{f:04d}.jpg', rgb[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    S.cache = {}
    t = time.process_time(); o = S(f, rgb); dt = time.process_time() - t
    ts.append(dt)
    cv2.imwrite(f'{out}/a_{f:04d}.jpg', o[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(f, S.mode(f), round(dt, 3), flush=True)
print('mean cpu s', round(float(np.mean(ts)), 3), 'max', round(float(np.max(ts)), 3))

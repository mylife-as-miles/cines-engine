"""ssdbg.py OUT f1 f2 ... -- source with the set-shadow figure mask (red) and inked lines (green), 960 wide."""
import sys, os
sys.path.insert(0, '/dev/shm/mw/look_a'); sys.path.insert(0, '/dev/shm/mw/lib')
import cv2, numpy as np, shade, frames
S = shade.Shader(); rows = []
for f in [int(x) for x in sys.argv[2:]]:
    pth = f'/dev/shm/mw/test/f_{f:04d}.png'
    rgb = cv2.imread(pth)[..., ::-1].copy() if os.path.exists(pth) else frames.read(f, 1)[0]
    did = frames.drawing_id(f); mode = S.mode(did); opts = dict(S.opts(did))
    ks = S.setshade(did)
    if ks > 0: opts['ss'] = ks
    if ks >= 1: opts['setwash'] = 1
    F = S.analyse(rgb, mode, opts)
    v = cv2.resize(rgb[..., ::-1], (960, 540), interpolation=cv2.INTER_AREA).astype(np.float32)
    if 'ss' in F:
        m = cv2.resize(F['ss']['fig'], (960, 540))
        v = v * (1 - 0.5 * m[..., None]) + np.array([0, 0, 255], np.float32) * 0.5 * m[..., None]
        for x1, y1, x2, y2, al in F['ss']['lines']:
            cv2.line(v, (int(x1 / 2), int(y1 / 2)), (int(x2 / 2), int(y2 / 2)), (0, 255 * al, 0), 2)
    if 'form' in F:
        fm = cv2.resize((F['form'] > 0).astype(np.float32), (960, 540))
        v = v * (1 - 0.45 * fm[..., None]) + np.array([255, 80, 0], np.float32) * 0.45 * fm[..., None]
    v = np.clip(v, 0, 255).astype(np.uint8)
    cv2.putText(v, '%d ks=%.2f %s' % (f, ks, mode), (8, 26), 0, 0.8, (0, 255, 255), 2)
    rows.append(v)
cv2.imwrite(sys.argv[1], np.vstack(rows), [1, 85])

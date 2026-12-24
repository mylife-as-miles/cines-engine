import sys, numpy as np, cv2
sys.path.insert(0, '/dev/shm/mw/lib'); sys.path.insert(0, '/dev/shm/mw/fix_catch')
import frames, importlib, fix_catch
importlib.reload(fix_catch)
H = '/dev/shm/mw/fix_catch/'
A = frames.read(2712, 21)  # 2712..2732
B = np.stack([fix_catch.apply(2712 + k, A[k]) for k in range(21)])
# determinism and untouched-neighbour checks
B2 = np.stack([fix_catch.apply(2712 + k, A[k]) for k in range(21)])
rep = ['deterministic: %s' % bool((B == B2).all())]
for k in range(21):
    n = int(np.any(A[k] != B[k], axis=2).sum())
    if n: rep.append('frame %d changed px %d' % (2712 + k, n))
# before|after sheet 2716-2728, each full frame at 640 px
rows = []
for i in range(2716, 2729):
    k = i - 2712
    a = cv2.resize(A[k], (640, 360), interpolation=cv2.INTER_AREA)
    b = cv2.resize(B[k], (640, 360), interpolation=cv2.INTER_AREA)
    lab = np.zeros((360, 90, 3), np.uint8)
    cv2.putText(lab, str(i), (6, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    if i in fix_catch.FRAMES:
        cv2.putText(lab, 'FIX', (6, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 80, 80), 2)
    rows.append(np.hstack([lab, a, np.full((360, 8, 3), 255, np.uint8), b]))
    rows.append(np.full((6, rows[-1].shape[1], 3), 40, np.uint8))
sheet = np.vstack(rows)
cv2.imwrite(H + 'sheet_before_after_2716_2728.jpg', sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
# hand at full size, 2720-2725 (after), and 2722 before|after
for i in range(2720, 2726):
    k = i - 2712
    cv2.imwrite(H + 'hand_full_%d.jpg' % i, B[k][0:1080, 0:1920][..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
k = 10
cv2.imwrite(H + 'hand_2722_before_after_fullsize.jpg', np.hstack([A[k][30:720, 260:1300], np.full((690, 8, 3), 255, np.uint8), B[k][30:720, 260:1300]])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
# colour/size pop check: mean colour of the frame and of the skin in each frame
for i in range(2719, 2727):
    k = i - 2712
    f = B[k].astype(np.float32)
    skin = (f[..., 0] > f[..., 2] + 50) & (f[..., 0] > f[..., 1] + 30) & (f.max(2) > 120)
    rep.append('%d frame mean %s  skin share %.3f  skin mean %s' % (i, f.reshape(-1, 3).mean(0).round(1), skin.mean(), f[skin].mean(0).round(1)))
open(H + 'out.txt', 'w').write('\n'.join(rep))

"""smear_final.jpg: worst frame of each grade-3 and grade-2 range at 640x360, labelled.
Grade 3 first, then grade 2, each in film order."""
import sys, json, cv2, numpy as np
sys.path.insert(0, '/dev/shm/mw/lib')
import frames

C = json.load(open('/dev/shm/mw/smear/smear_ranges.json'))
sel = [d for d in C if d['grade'] == 3] + [d for d in C if d['grade'] == 2]
W, H, cols, cap = 640, 360, 4, 44
rows = (len(sel) + cols - 1) // cols
S = np.full((rows * (H + cap + 4) + 40, cols * (W + 4), 3), 20, np.uint8)
cv2.putText(S, 'Mutant World master v2 - smear map: worst frame of each grade-3 (red) and grade-2 (amber) stretch',
            (8, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 1, cv2.LINE_AA)
for i, d in enumerate(sel):
    f = d['worst']
    im = cv2.cvtColor(cv2.resize(frames.read(f, 1)[0], (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)
    r, c = divmod(i, cols)
    x, y = c * (W + 4), 40 + r * (H + cap + 4)
    col = (40, 40, 220) if d['grade'] == 3 else (30, 160, 230)
    cv2.rectangle(S, (x, y), (x + W - 1, y + cap - 1), col, -1)
    t1 = 'frame %d   [%d-%d]  grade %d' % (f, d['start'], d['end'], d['grade'])
    cv2.putText(S, t1, (x + 6, y + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(S, d['what'][:74], (x + 6, y + 37), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
    S[y + cap:y + cap + H, x:x + W] = im
cv2.imwrite('/dev/shm/mw/smear/smear_final.jpg', S, [cv2.IMWRITE_JPEG_QUALITY, 86])
print(S.shape, len(sel))

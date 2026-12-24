# A 6-frame review sheet (2 x 3) with the shot time and the words under each frame.
import sys, cv2, numpy as np
shot, ts, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3]; notes = sys.argv[4].split("|")
tiles = []
for t, n in zip(ts, notes):
    im = cv2.imread(f"out/gfx3/page/test/{shot}_{t}.png"); bar = np.full((34, im.shape[1], 3), 14, np.uint8)
    cv2.putText(bar, f"{shot}  {float(t):.2f} s  (frame {round(float(t) * 24)})   {n}", (10, 23), cv2.FONT_HERSHEY_SIMPLEX, .55, (225, 225, 225), 1, cv2.LINE_AA)
    tiles.append(np.vstack([im, bar]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, 6, 2)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(out)

"""paint_cord.py color_window.png color_window_graded.png : after re-rendering scenes safe_room window, paint out the hoodie's
stray cord at her left cuff (our own render, over plain background). The coordinates belong to that one camera at 1920x1080."""
import sys
import cv2, numpy as np
for f in sys.argv[1:]:
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.line(m, (1033, 666), (1053, 670), 255, 7)
    rgb = im[..., :3]
    fixed = cv2.inpaint(rgb, m, 4, cv2.INPAINT_TELEA)
    noise = np.random.RandomState(3).normal(0, 1.2, rgb.shape[:2])[..., None]          # a little of the render's grain back
    fixed = np.where(m[..., None] > 0, np.clip(fixed + noise, 0, 255).astype(np.uint8), fixed)
    im[..., :3] = fixed
    cv2.imwrite(f, im)
    print("painted", f.rsplit("/", 1)[-1], im.shape)

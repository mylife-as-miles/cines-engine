"""roomsheet.py OUT.jpg cols width pic pic ...: finished pictures side by side, no text."""
import sys, cv2, numpy as np
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); h = w * 9 // 16; g = 14
I = [cv2.resize(cv2.imread(p), (w, h), interpolation=cv2.INTER_AREA if w <= 1920 else cv2.INTER_LANCZOS4) for p in sys.argv[4:]]
rows = -(-len(I) // cols); S = np.full((rows * h + (rows + 1) * g, cols * w + (cols + 1) * g, 3), 16, np.uint8)
for i, a in enumerate(I): y, x = g + (i // cols) * (h + g), g + (i % cols) * (w + g); S[y:y + h, x:x + w] = a
cv2.imwrite(out, S, [1, 93]); print(out, S.shape)

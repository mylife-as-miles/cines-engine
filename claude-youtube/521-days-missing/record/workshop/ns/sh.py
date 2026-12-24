import sys
from PIL import Image
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
f = sys.argv[4:]
ims = [Image.open(p).convert('RGB') for p in f]
h = int(w * ims[0].size[1] / ims[0].size[0])
rows = (len(f) + cols - 1) // cols
im = Image.new('RGB', (cols * w, rows * h))
import numpy as np
for i, (p, q) in enumerate(zip(f, ims)):
    a = np.asarray(q, float) @ [0.2126, 0.7152, 0.0722]
    print(p.split('/')[-1], 'mean %.0f p50 %.0f p90 %.0f p99 %.0f' % (a.mean(), *np.percentile(a, [50, 90, 99])))
    im.paste(q.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
im.save(out)

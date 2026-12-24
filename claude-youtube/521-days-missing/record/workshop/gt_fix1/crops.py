import sys
from PIL import Image
S = '$WORK/gt_fix1/'
s = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
z = int(sys.argv[3]) if len(sys.argv) > 3 else 3
boxes = [(115, 215, 215, 335), (335, 200, 435, 320), (530, 165, 640, 310), (715, 160, 835, 300)]
boxes = [tuple(int(v * s) for v in b) for b in boxes]
for f in sys.argv[1].split(','):
    im = Image.open(f).convert('RGB')
    tiles = [im.crop(b).resize(((b[2] - b[0]) * z, (b[3] - b[1]) * z), Image.NEAREST) for b in boxes]
    W = sum(t.width for t in tiles) + 30
    H = max(t.height for t in tiles)
    out = Image.new('RGB', (W, H), (60, 0, 60))
    x = 0
    for t in tiles:
        out.paste(t, (x, 0))
        x += t.width + 10
    out.save(S + 'crop_' + f)

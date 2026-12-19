"""Frame-to-frame change of a PNG sequence: flags pops (a frame much unlike both neighbours) and holds (no change).
   python3 tools/scout/framediff.py out/capture/chronicles/library-entrance"""
import sys, glob
from PIL import Image, ImageChops, ImageStat
files = sorted(glob.glob(sys.argv[1].rstrip('/') + '/f*.png'))
small = [Image.open(f).convert('L').resize((240, 135)) for f in files]
d = [ImageStat.Stat(ImageChops.difference(a, b)).mean[0] for a, b in zip(small, small[1:])]
print(f'{len(files)} frames; change per frame: median {sorted(d)[len(d)//2]:.2f}, max {max(d):.2f} at f{d.index(max(d))}->f{d.index(max(d))+1}')
for i in range(1, len(d)):
    near = sorted(d[max(0, i - 4):i] + d[i + 1:i + 5])
    base = near[len(near)//2] if near else 0
    if d[i] > 2.5 * base + 1.5: print(f'  jump f{i}->f{i+1}: {d[i]:.2f} (neighbours ~{base:.2f})')
holds = [i for i, v in enumerate(d) if v < 0.05]
if holds: print(f'  unchanged pairs: {len(holds)} (first at f{holds[0]})')

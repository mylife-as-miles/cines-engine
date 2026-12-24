"""Side-by-side: source scaled up plain (Lanczos to 1920x1080) | upscale, full frame (half size) and a 1:1 crop.
python3 sbs.py SRC UP OUT.jpg FRAME x0,y0 [label]   (crop is 900x540 at x0,y0 in 1920x1080 space)"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

RGB = "format=rgb24"


def grab(video, n, plain_up):
    vf = f"select='eq(n\\,{n})',"
    if plain_up:
        vf += "scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc,"
    else:
        vf += "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int,"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', video, '-map', '0:v:0', '-vf', vf + RGB,
                          '-fps_mode', 'passthrough', '-frames:v', '1', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)


src, up, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
x0, y0 = (int(v) for v in sys.argv[5].split(','))
label = sys.argv[6] if len(sys.argv) > 6 else ''
S, U = grab(src, n, True), grab(up, n, False)
cw, ch, g = 900, 540, 12
W = 2 * cw + g
fh = round(1080 * cw / 1920)
sheet = Image.new('RGB', (W, 28 + fh + g + ch), (20, 20, 20))
d = ImageDraw.Draw(sheet)
d.text((8, 8), f"frame {n} ({n / 24:.2f} s) {label}   left: source Lanczos (plain)   right: Real-ESRGAN upscale   "
               f"bottom: 1:1 crop at {x0},{y0}", fill=(255, 230, 0))
for i, A in enumerate((S, U)):
    sheet.paste(Image.fromarray(A).resize((cw, fh), Image.LANCZOS), (i * (cw + g), 28))
    c = A[y0:y0 + ch, x0:x0 + cw]
    sheet.paste(Image.fromarray(c), (i * (cw + g), 28 + fh + g))
# mark the crop on the full frames
for i in range(2):
    s = cw / 1920
    d.rectangle([i * (cw + g) + x0 * s, 28 + y0 * s, i * (cw + g) + (x0 + cw) * s, 28 + (y0 + ch) * s], outline=(255, 230, 0))
sheet.save(out, quality=92)
m = (U.astype(np.float32).mean((0, 1)) - S.astype(np.float32).mean((0, 1)))
print(f"{out}: mean RGB upscale minus source {m[0]:+.2f} {m[1]:+.2f} {m[2]:+.2f}")

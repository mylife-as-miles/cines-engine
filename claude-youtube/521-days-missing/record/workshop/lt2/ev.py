"""ev.py in.png out_prefix ev [ev...]: what a shot would look like at another exposure (channels treated as neutral)."""
import sys, numpy as np, subprocess, re, os
from PIL import Image
S = os.environ["S"]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", S + "/ramp.png", "-f", "rawvideo", "-pix_fmt", "gray16le", "-"], capture_output=True).stdout
T = np.frombuffer(raw, np.uint16).reshape(4, -1)[0] / 65535.0
lin = 10 ** np.linspace(-5, 2, len(T)); T = np.maximum.accumulate(T) + np.arange(len(T)) * 1e-9
G = re.search(r'GRADE = \((.*?)\)\nCOLD_GRADE', open(os.environ["ROOT"] + "/scenes/shoot.py").read(), re.S).group(1)
G = eval("(" + G + ")")
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")) / 255.0
L = np.interp(a, T, np.log10(lin))
for e in sys.argv[3:]:
    b = np.interp(L + float(e) * np.log10(2), np.log10(lin), T)
    p = f"{sys.argv[2]}_{e}.png"; Image.fromarray((b * 255 + .5).astype(np.uint8)).save(p)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", G, p.replace(".png", "_graded.png")], check=True)

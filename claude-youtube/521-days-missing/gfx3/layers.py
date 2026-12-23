"""Light laid over a finished clip, where a new render would change nothing else.   layers.py SHOT PLAIN.mp4 OUT.mp4 [--still n,n OUT.jpg]

v2-04-03b  at the end her window's orange grows until it carries on a phone, and the thousands of others sink by a third.
v2-03-03   the small town's own light swells once, slowly, in pale gold, while the other towns sink: one among many, and this one is meant.
"""
import subprocess, sys
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 24
LIN = ((np.arange(256) / 255) ** 2.4).astype(np.float32); ORANGE = np.array([1.0, .225, .014], np.float32); PALE = np.array([1.0, .64, .25], np.float32)      # (the film's tone takes a third of the colour out of the map)
def ss(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def back(l, n): e = np.power(np.clip(l, 0, 1), 1 / 2.4, dtype=np.float32) * 255; return np.clip(e + np.random.RandomState(n).uniform(0, 1, e.shape[:2] + (1, )).astype(np.float32), 0, 255).astype(np.uint8)      # a little noise in place of steps
yy, xx = np.mgrid[:H, :W].astype(np.float32)


def town(im, n):
    k = ss(58, 84, n)
    if k <= 0: return im
    l = LIN[im]; cx, cy = 1088.8, 604.1 + .7 * ss(60, 82, n); r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    R, G_, B = l[..., 0], l[..., 1], l[..., 2]; w = np.clip(R - .42 * B, 0, None); others = w / (w + .012) * sm(.45, .72, G_ / np.maximum(R, .004)); l = l * (1 - .50 * k * others)[..., None]
    tight, wide = k * .46 * np.exp(-r2 / (2 * 7.5 ** 2)) * (1 - .85 * sm(.3, .8, l[..., 0])), k * (.080 * np.exp(-r2 / (2 * 22. ** 2)) + .016 * np.exp(-r2 / (2 * 60. ** 2))); a = tight + wide
    l = l * (1 - np.minimum(.72, 7 * a) * (1 - sm(.12, .5, l.max(-1))))[..., None] + a[..., None] * ORANGE       # the glow stands in the snow air before the blue night, so it stays orange
    return back(l, n)


def huntington(im, n):
    """The film uses frames 54 to 102: the swell begins with the shot, stands while the voice says what the place is, and settles."""
    from shots_map import HUNT, broad_view
    a, b = ss(50, 72, n), ss(80, 101, n); k = a * (1 - .45 * b)
    if a <= 0: return im
    cam, d, rel = broad_view(103 / FPS)(n / FPS); q, _ = cam.ndc((*HUNT, .95 * rel), W / H); cx, cy = (q[0] * .5 + .5) * W, (.5 - q[1] * .5) * H; r2 = (xx - cx) ** 2 + ((yy - cy) * 1.15) ** 2
    l = LIN[im]; R, G_, B = l[..., 0], l[..., 1], l[..., 2]; w = np.clip(R - .92 * B, 0, None); others = w / (w + .02) * (1 - np.exp(-r2 / (2 * 30. ** 2))); l = l * (1 - .45 * a * others)[..., None]
    land = .35 + .65 * np.clip(l @ np.array([.3, .6, .1], np.float32) / .07, 0, 1.6)                                       # the light lies on the hills, so their relief stays in it
    g = k * (1.0 * np.exp(-r2 / (2 * 6.4 ** 2)) + .46 * np.exp(-r2 / (2 * 15. ** 2)) + land * (.17 * np.exp(-r2 / (2 * 38. ** 2)) + .040 * np.exp(-r2 / (2 * 95. ** 2))))
    return back(l + g[..., None] * PALE, n)


SHOTS = {"v2-04-03b": town, "v2-03-03": huntington}


def frames(v):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(v), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); n = 0
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield n, np.frombuffer(b, np.uint8).reshape(H, W, 3); n += 1


if __name__ == "__main__":
    f = SHOTS[sys.argv[1]]
    if "--still" in sys.argv:
        i = sys.argv.index("--still"); want = [int(v) for v in sys.argv[i + 1].split(",")]; o = []
        for n, im in frames(sys.argv[2]):
            if n in want: o.append(np.hstack([im, f(im, n)]))
        np.save(sys.argv[i + 2], np.stack(o)); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd", "-c:v", "libx264", "-crf", "11", "-preset", "fast",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[3]], stdin=subprocess.PIPE)
    for n, im in frames(sys.argv[2]): ff.stdin.write(f(im, n).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())

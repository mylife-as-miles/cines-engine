"""places.py OUT.jpg COLS WIDTH item …  item = shot id:frame (film shot) or pic:PATH.png:TONEID ; the finishing curve is on all of them"""
import sys, subprocess, numpy as np, cv2, json
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools")
import finish_lut, pathlib
R = pathlib.Path("/home/user/cines-engine/claude-youtube/521-days-missing"); S = "$WORK"
out, cols, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = W * 9 // 16; T = []
for it in sys.argv[4:]:
    if it.startswith("pic:"):
        src, t = it[4:].split(":")[0], None
    else:
        i, f = it.split(":"); src = str(R / f"out/film/shots/{i}.mp4"); t = int(f) / 24
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t:.4f}"] if t is not None else []) + ["-i", src, "-frames:v", "1", "-vf", finish_lut.FILTER + f",scale={W}:{H}:flags=lanczos,format=bgr24", "-f", "rawvideo", "-"]
    b = subprocess.run(cmd, capture_output=True, cwd=R).stdout
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == H * W * 3 else np.zeros((H, W, 3), np.uint8)
    if len(b) != H * W * 3: print("no picture for", it)
    T.append(im)
g = 8; rows = -(-len(T) // cols); C = np.full((rows * H + (rows - 1) * g, cols * W + (cols - 1) * g, 3), 12, np.uint8)
for k, im in enumerate(T):
    r, c = divmod(k, cols); C[r * (H + g):r * (H + g) + H, c * (W + g):c * (W + g) + W] = im
cv2.imwrite(out, C, [1, 90]); print(out, C.shape)

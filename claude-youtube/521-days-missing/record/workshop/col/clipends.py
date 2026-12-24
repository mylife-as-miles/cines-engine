"""clipends.py OUT.jpg WIDTH file.mp4[:first,mid,last] …  : first, middle and last frame of each finished clip, side by side, with the finishing curve"""
import sys, subprocess, json, numpy as np, cv2
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools"); import finish_lut
R = "/home/user/cines-engine/claude-youtube/521-days-missing"; out, W = sys.argv[1], int(sys.argv[2]); H = W * 9 // 16; rows = []
for a in sys.argv[3:]:
    f, _, fr = a.partition(":")
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True, cwd=R).stdout.strip().split(",")[0])
    fr = [int(x) for x in fr.split(",")] if fr else [0, n // 2, n - 1]
    row = []
    for k in fr:
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, (k - .25) / 24):.4f}", "-i", f, "-frames:v", "1", "-vf", finish_lut.FILTER + f",scale={W}:{H}:flags=area,format=bgr24", "-f", "rawvideo", "-"], capture_output=True, cwd=R).stdout
        row.append(np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == H * W * 3 else np.zeros((H, W, 3), np.uint8))
    rows.append(np.concatenate(row, 1)); print(f, n, "frames")
w = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(out, np.concatenate(rows, 0), [1, 90])

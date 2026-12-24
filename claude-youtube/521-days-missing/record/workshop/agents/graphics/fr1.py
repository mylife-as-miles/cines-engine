"""fr1.py OUT.jpg WIDTH VIDEO:frame[,frame..] ...: single frames of videos at real size, reduced to WIDTH each, two side by side; optional tone=ID before a video puts it under that shot's tone."""
import subprocess, sys, json; import cv2, numpy as np
R = "/home/user/cines-engine/claude-youtube/521-days-missing"; sys.path.insert(0, R + "/tools")
def one(v, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0, n / 24 - .001):.4f}", "-i", v, "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(1080, 1920, 3).copy()
if __name__ == "__main__":
    out, W, *A = sys.argv[1:]; W = int(W); T = None; ims = []
    for a in A:
        if a.startswith("tone="):
            import tone; T = tone.table().get(a[5:]) if a != "tone=" else None; continue
        v, f = a.rsplit(":", 1)
        for n in f.split(","):
            im = one(v, int(n)); im = tone.apply(im, T, int(n) / 24) if T else im; ims.append(cv2.resize(im, (W, W * 9 // 16), interpolation=cv2.INTER_AREA))
    c = 2 if W < 1000 else 1; rows = [np.hstack(ims[i:i + c] + [np.zeros_like(ims[0])] * (c - len(ims[i:i + c]))) for i in range(0, len(ims), c)]; cv2.imwrite(out, np.vstack(rows)[..., ::-1], [1, 92])

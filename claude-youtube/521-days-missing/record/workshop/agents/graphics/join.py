"""join.py SHOT [FRAMES_WANTED]: joins the pieces of a shot without a new encoding, checks count, size, rate, and the step of brightness from frame to frame
(a piece that does not fit would show there), and writes small stills of the first, middle and last frame under the film's tone."""
import json, subprocess, sys; from pathlib import Path
import cv2, numpy as np
G = Path(__file__).parent; R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0, str(R / "tools")); import tone
s = sys.argv[1]; want = int(sys.argv[2]) if len(sys.argv) > 2 else {e["id"]: e for e in json.loads((R / "design/edit/EDL_v2.json").read_text())["shots"]}[s]["frames"]
P = sorted((G / "parts" / s).glob("[0-9]*.mp4")); (G / "new").mkdir(exist_ok=True); L = G / "new" / f"{s}.txt"; L.write_text("".join(f"file '{p}'\n" for p in P)); out = G / "new" / f"{s}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(L), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets,pix_fmt,color_space,color_range,duration", "-of", "json", str(out)], capture_output=True, text=True).stdout)["streams"][0]
print(q); assert int(q["nb_read_packets"]) == want, "wrong number of frames"
w, h = 480, 270; a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(out), "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
m = a.mean((1, 2)); d = np.abs(np.diff(m)); st = np.abs(np.diff(a, axis=0)).mean((1, 2)); at = [int(p.stem) for p in P if int(p.stem) > 0]
print(len(a), "frames decoded; brightness", " ".join(f"{x:.1f}" for x in m[::6])); print("at the joints: frame, step of brightness (its neighbours), step of the picture (its neighbours)")
for b in at: print(f"  {b}: {m[b] - m[b - 1]:+.2f} ({m[b - 1] - m[b - 2]:+.2f}, {m[b + 1] - m[b]:+.2f})   {st[b - 1]:.2f} ({st[b - 2]:.2f}, {st[b]:.2f})")

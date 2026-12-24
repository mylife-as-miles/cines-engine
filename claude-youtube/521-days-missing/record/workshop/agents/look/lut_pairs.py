"""lut_pairs.py OUT.jpg WIDTH id:frame ...   finished shots before | after the finishing filter, exactly as ffmpeg applies it at the join.
Prints the luma (0-255) of the pictures before and after. frame: number, m = middle, e = last"""
import sys, subprocess, json, numpy as np, cv2
sys.path.insert(0, "tools"); import finish_lut as F
cv2.setNumThreads(1); W, H = 1920, 1080
E = {s["id"]: s for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}
def go(cmd, inp=None): 
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if r.stderr: print(r.stderr.decode()[:300])
    return r.stdout
RAW = ["-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", "24", "-color_range", "tv", "-colorspace", "bt709", "-i", "-"]
def rgb(yuv): return np.frombuffer(go(["ffmpeg", "-v", "error", *RAW, "-vf", "scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=bgr24", "-f", "rawvideo", "-"], yuv), np.uint8).reshape(H, W, 3)
out, wd = sys.argv[1], int(sys.argv[2]); T = []; tab = []
print(f"{'shot':14s} {'before  mean p90 p99 max':28s} {'after  mean p90 p99 max':28s}  over 245: before / after %")
for a in sys.argv[3:]:
    i, f = a.split(":"); p = f"out/film/shots/{i}.mp4"
    n = int(go(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p]).decode().strip().strip(","))
    k = n - 1 if f == "e" else n // 2 if f == "m" else int(f)
    b = go(["ffmpeg", "-v", "error", "-i", p, "-vf", f"select=eq(n\\,{k})", "-frames:v", "1", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"])
    c = go(["ffmpeg", "-v", "error", *RAW, "-vf", F.FILTER, "-f", "rawvideo", "-"], b)
    q = [np.clip((np.frombuffer(v, np.uint8)[:W * H].astype(np.float32) - 16) * 255 / 219, 0, 255) for v in (b, c)]
    m = [(x.mean(), np.percentile(x, 90), np.percentile(x, 99), x.max(), 100 * (x > 245).mean()) for x in q]
    print(f"{i+':'+str(k):14s} {m[0][0]:6.0f} {m[0][1]:4.0f} {m[0][2]:4.0f} {m[0][3]:4.0f}        {m[1][0]:6.0f} {m[1][1]:4.0f} {m[1][2]:4.0f} {m[1][3]:4.0f}         {m[0][4]:.2f} / {m[1][4]:.2f}", flush=True)
    r = [cv2.resize(rgb(v), (wd, wd * 9 // 16), interpolation=cv2.INTER_AREA) for v in (b, c)]
    cv2.putText(r[0], f"{i}:{k}", (8, wd * 9 // 16 - 10), 0, .45, (255, 255, 255), 1, 16); T.append(np.hstack(r))
cols = max(1, 1600 // (2 * wd))
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[j:j + cols]) for j in range(0, len(T), cols)]), [1, 91])

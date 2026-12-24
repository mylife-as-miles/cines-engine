"""pages.py [FIRST LAST] : for the reviewers. Every film shot as a strip of its first, second-third and last pictures (4 pictures, 640 px),
its id, time and narration under it; 5 strips a page. Strips are kept and only made again when the shot is filmed again."""
import sys, os, json, subprocess, textwrap, numpy as np, cv2
R = "/home/user/cines-engine/claude-youtube/521-days-missing"; S = "$WORK"
sys.path.insert(0, R + "/tools"); import finish_lut; os.chdir(R); import assemble as A
E = json.load(open("design/edit/EDL_v2.json")); T = json.load(open("audio/vo/timing_v2.json")); D = S + "/review_c/"
sh = E["shots"]; t = 0
for s in sh: s["_t"] = t / 24; t += s["frames"]
ids = [s["id"] for s in sh]; a, b = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (ids[0], ids[-1]); part = sh[ids.index(a):ids.index(b) + 1]
V = E["voice"]
def clock(x): return f"{int(x // 60)}:{x % 60:05.2f}"
def said(s):
    a0, a1 = s["_t"], s["_t"] + s["frames"] / 24; out = []
    for v in V:
        v0 = v["start"]; v1 = v0 + v["speech"]
        if min(a1, v1) - max(a0, v0) > .15: out.append(f"[{v['id']}] {v.get('text', '')}")
    return "  ".join(out)
W, H = 640, 360; strips = []; made = missing = 0
for s in part:
    f = f"out/film/shots/{s['id']}.mp4"; n = s["frames"]; o = f"{D}strips/{s['id']}.jpg"
    if not os.path.exists(f) or not A.is_current(s): missing += 1; strips.append((s, None)); continue
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(f):
        k = [0, n // 3, 2 * n // 3, n - 1]; sel = "+".join(f"eq(n\\,{x})" for x in k)
        r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", f, "-vf", f"select='{sel}'," + finish_lut.FILTER + f",scale={W}:{H}:flags=area,format=bgr24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
        m = len(r) // (W * H * 3); P = np.frombuffer(r[:m * W * H * 3], np.uint8).reshape(m, H, W, 3)
        if m < 4: print("short", s["id"], m); missing += 1; strips.append((s, None)); continue
        cv2.imwrite(o, np.concatenate(list(P), 1), [1, 90]); made += 1
    strips.append((s, o))
for i in range(0, len(strips), 5):
    rows = []
    for s, o in strips[i:i + 5]:
        im = cv2.imread(o) if o else np.full((H, 4 * W, 3), 40, np.uint8); bar = np.full((56, 4 * W, 3), 235, np.uint8)
        cv2.putText(bar, f"{s['id']}   {clock(s['_t'])}   {s['frames'] / 24:.1f} s" + ("" if o else "   NOT FILMED YET"), (10, 22), 0, .62, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(bar, said(s)[:210].replace("’", "'").replace("“", '"').replace("”", '"'), (10, 46), 0, .52, (30, 30, 30), 1, cv2.LINE_AA); rows += [im, bar]
    cv2.imwrite(f"{D}pages/{strips[i][0]['id']}.jpg", np.concatenate(rows, 0), [1, 88])
print(f"{len(part)} shots, {made} new strips, {missing} missing, {-(-len(strips) // 5)} pages")

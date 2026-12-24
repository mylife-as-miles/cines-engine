"""ocr_film.py FILM.mp4 [step_frames]: reads all lettering in the film by machine and says where a private word stands (never which one).
The words come from the saved pages through private_words.py's own finder; nothing of them is printed or written down."""
import io, re, subprocess, sys, contextlib, runpy, json, os
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
S = "$WORK"
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"
sys.argv, args = [S + "/agents/facts/private_words.py"], sys.argv[1:]
with contextlib.redirect_stdout(io.StringIO()):
    kinds = runpy.run_path(S + "/agents/facts/private_words.py")["kinds"]
words = {k: re.sub(r"[^a-z]", "", w.lower()) for k, w in kinds.items()}
film, step = args[0], int(args[1]) if len(args) > 1 else 12
only = set(args[2:])
shots = json.load(open(R + "design/edit/EDL_v2.json"))["shots"]


def near(a, b):
    """edit distance, small and plain"""
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


def read(job):
    f, im = job; out = []
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(3, (8, 8)).apply(g); g = cv2.resize(g, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    for pic in (g, 255 - g):
        ok, b = cv2.imencode(".png", pic)
        r = subprocess.run(["tesseract", "-", "-", "--psm", "11", "-l", "eng"], input=b.tobytes(), capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT="1")).stdout.decode("utf8", "ignore")
        out += re.findall(r"[A-Za-z']{3,}", r)
    return f, out


def frames():
    c = cv2.VideoCapture(film); i = 0
    while True:
        if not c.grab(): return
        if i % step == 0 and (not only or next(x["id"] for x in shots if x["start_frame"] <= i < x["start_frame"] + x["frames"]) in only):
            ok, im = c.retrieve(); yield i, im
        i += 1


hits, seen, n = [], {}, 0
with ThreadPoolExecutor(3) as pool:
    jobs = []
    def take():
        global n
        f, out = jobs.pop(0).result(); n += 1
        s = next(x for x in shots if x["start_frame"] <= f < x["start_frame"] + x["frames"])["id"]; seen.setdefault(s, set()).update(w for w in out if len(w) > 3)
        for w in out:
            v = re.sub(r"[^a-z]", "", w.lower())
            for k, p in words.items():
                if len(p) < 4: bad = v == p
                else: bad = p in v or (abs(len(v) - len(p)) <= 1 and near(v, p) <= (1 if len(p) > 5 else 0))
                if bad: hits.append((s, round(f / 24, 2), k, "exact" if v == p else "like"))
    for j in frames():
        jobs.append(pool.submit(read, j))
        if len(jobs) > 6: take()
    while jobs: take()
print("pictures read:", n, "| shots with lettering:", len([1 for v in seen.values() if v]), "| private words:", len(hits))
for h in hits[:40]: print("  ", h)
clean = {s: sorted(v) for s, v in seen.items()}
low = set(words.values())
json.dump({s: [w for w in v if re.sub(r"[^a-z]", "", w.lower()) not in low] for s, v in clean.items()}, open(S + "/col/ocr_words.json", "w"), indent=0)

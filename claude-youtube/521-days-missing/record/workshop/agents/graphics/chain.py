"""chain.py: my full-size renders, one slice after the other (outside the heavy lock: allowed by main at 01:13 until my clips are done; one process).
todo.txt holds lines SHOT SUB STEP [FROM TO]; it is read again after every slice, so lines can be added, moved or taken out while it runs."""
import json, os, subprocess, time
from pathlib import Path
G = Path(__file__).parent; R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); PY = str(G.parents[1] / "gfxenv/bin/python"); LOCK = str(G.parent / "heavy.lock")
say = lambda *a: print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)
def slices(l):
    s, sub, step, *ab = l.split(); n = {e["id"]: e for e in json.loads((R / "design/edit/EDL_v2.json").read_text())["shots"]}[s]["frames"]; a, b = map(int, ab) if ab else (0, n)
    return s, sub, [(x, min(x + int(step), b)) for x in range(a, b, int(step))]
while True:
    todo = [l for l in (G / "todo.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]; job = None
    for l in todo:
        s, sub, S = slices(l); d = G / "parts" / s; d.mkdir(parents=True, exist_ok=True); left = [q for q in S if not (d / f"{q[0]:04d}.mp4").exists()]
        if left: job = (s, sub, left[0], d, len(left)); break
        if not (d / "all").exists(): (d / "all").touch(); say("ALL PIECES", s)
    if job is None:
        if (G / "stop").exists(): break
        time.sleep(5); continue
    s, sub, (a, b), d, k = job; tmp = d / f".{a:04d}.mp4"; t0 = time.time()
    r = subprocess.run(["bash", "-c", f"echo $(date -u +%s) > {d}/.got; exec {PY} gfx3/render.py {s} --sub {sub} --from {a} --to {b} --out {tmp}"], cwd=R, env={**os.environ, "GFX_AG": (G / "ag").read_text().strip()}, capture_output=True, text=True)
    got = float((d / ".got").read_text() or t0)
    if r.returncode or not tmp.exists(): say("FAILED", s, a, b, (r.stderr or r.stdout)[-600:]); time.sleep(20); continue
    tmp.rename(d / f"{a:04d}.mp4"); say(s, f"{a}-{b - 1}", f"{(time.time() - got) / (b - a):.1f} s a frame, waited {got - t0:.0f} s, {k - 1} slices left")

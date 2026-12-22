"""One line for every room render, in the order the film needs them.

    python tools/room_queue.py add 1 call_room wide,listen,over out/stages/call_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
    python tools/room_queue.py list                       # what is waiting, running, done or failed
    python tools/room_queue.py drop call_room over        # take waiting cameras out again (no camera: the whole stage)
    BPY=<bpy python> python tools/room_queue.py run       # render them one after another

Every camera is its own entry (out/stages/.queue), so the next picture is always the most urgent one: 0 = previews, then the
rooms by number. `add` returns at once; nobody has to wait in line. `run` stops by itself after --minutes and goes on when it
is started again; a camera that was cut off is rendered again. Options after the output path go to scenes/shoot.py unchanged;
--env KEY=VALUE (before the priority) sets a stage's dial. `GFXPY=<python with numba> depth PRIO STAGE cam,cam
--moves design/edit/moves.json` puts scenes/depth.py in the same line.
A render starts only when 4.2 GB of memory are free; one that the kernel stopped for lack of memory goes back in line.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "out/stages/.queue"
WAITS = Path("/tmp/cines_queue_waits")


def entries(kind="wait"): return sorted(Q.glob(f"*.{kind}"))
def show(p): d = json.loads(p.read_text()); return f"{p.stem[:2]} {d['stage']}/{d['cam']} -> {d['out']}"


def add(v):
    env = {}
    while v[0] == "--env": k, x = v[1].split("=", 1); env[k] = x; v = v[2:]
    prio, stage, cams, out, opts = int(v[0]), v[1], v[2].split(","), v[3], v[4:]
    if not (ROOT / f"scenes/stages/{stage}.py").exists(): sys.exit(f"no stage {stage}")
    if not out.endswith(".png"): sys.exit("the output path ends in .png")
    waiting = {(d["stage"], d["cam"], d["out"]): p for p in entries() for d in [json.loads(p.read_text())]}
    for i, c in enumerate(cams):
        o = out.replace(".png", f"_{c}.png"); old = waiting.get((stage, c, o))
        if old: old.unlink()                                                  # asked for again: the newer order counts
        p = Q / f"{prio:02d}_{time.time_ns() // 1000 + i}_{stage}_{c}.wait"; p.with_suffix(".tmp").write_text(json.dumps(dict(stage=stage, cam=c, out=o, opts=opts, env=env))); p.with_suffix(".tmp").rename(p)
        print("queued", show(p))


def depth(v):
    p = Q / f"{int(v[0]):02d}_{time.time_ns() // 1000}_{v[1]}_depth.wait"
    p.write_text(json.dumps(dict(stage=v[1], cam=v[2], out=f"out/stages/{v[1]}/{v[2].split(',')[-1]}.depth.json", opts=v[3:], env={"GFXPY": os.environ.get("GFXPY", "")}, tool="scenes/depth.py"))); print("queued", show(p))


def free_gb(): return int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) / 1e6


def run(minutes):
    t0 = time.time(); bpy = os.environ.get("BPY") or sys.exit("BPY is not set")
    try: Path("/proc/self/oom_score_adj").write_text("-500")                    # if memory runs out, a small test goes, not a final
    except OSError: pass
    for p in entries("run"): p.rename(p.with_suffix(".wait")); print("again", show(p.with_suffix(".wait")), flush=True)
    while time.time() - t0 < minutes * 60:
        w = entries()
        if not w: time.sleep(5); continue
        if shutil.disk_usage(ROOT).free < 1.5e9: sys.exit("STOPPED: under 1.5 GB of disk left")
        t1 = time.time()
        while free_gb() < 4.2 and time.time() - t1 < 900: WAITS.touch(); time.sleep(3)          # no new test starts meanwhile
        WAITS.unlink(missing_ok=True)
        w = entries()
        if not w: continue
        p = w[0].with_suffix(".run"); w[0].rename(p); d = json.loads(p.read_text()); t = time.time(); log = p.with_suffix(".log")
        try: Path("/proc/self/autogroup").write_text("-3" if d.get("tool") else "-7")      # the pictures go before everybody's small tests; set anew each time, a job may have changed it for the whole line
        except OSError: pass
        with open(log, "w") as f:
            r = subprocess.run([bpy, "-I", d.get("tool", "scenes/shoot.py"), "--", d["stage"], d["cam"], *([] if d.get("tool") else [d["out"]]), *d["opts"]], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **d["env"]})
        if r.returncode in (-9, 137) and d.get("again", 0) < 3:
            d["again"] = d.get("again", 0) + 1; p.write_text(json.dumps(d)); p.rename(p.with_suffix(".wait")); print(f"AGAIN {d['stage']}/{d['cam']}: stopped for lack of memory", flush=True); time.sleep(20); continue
        text = log.read_text(); made = ROOT / d["out"]                      # a depth pass may keep its first file and only add second renders
        ok = r.returncode == 0 and made.exists() and (made.stat().st_mtime >= t or "DEPTH total" in text); p.rename(p.with_suffix(".done" if ok else ".fail"))
        got = next((float(l.split("after")[1].split()[0]) for l in text.splitlines() if "lock acquired" in l), 0)
        print(f"{'DONE' if ok else 'FAIL'} {p.stem[:2]} {d['stage']}/{d['cam']} {(time.time() - t - got) / 60:.1f} min {time.strftime('%H:%M')} {d['out']}" + ("" if ok else " | " + " ".join(text.split()[-24:])), flush=True)
        if not any(json.loads(x.read_text())["stage"] == d["stage"] and x.stem[:2] == p.stem[:2] for x in entries()): print(f"SET {p.stem[:2]} {d['stage']} has nothing left in line", flush=True)
    print(f"TIME: {len(entries())} still waiting, start me again", flush=True)


if __name__ == "__main__":
    Q.mkdir(parents=True, exist_ok=True); a = sys.argv[1:] or ["list"]
    if a[0] == "add": add(a[1:])
    elif a[0] == "depth": depth(a[1:])
    elif a[0] == "run": run(float(a[a.index("--minutes") + 1]) if "--minutes" in a else 100)
    elif a[0] == "drop":
        for p in entries():
            d = json.loads(p.read_text())
            if d["stage"] == a[1] and (len(a) < 3 or d["cam"] in a[2].split(",")): p.unlink(); print("dropped", d["stage"], d["cam"])
    else:
        for k in ("run", "wait", "fail", "done"):
            for p in entries(k): print(f"{k:5}", show(p))

"""Wait for Tripo tasks, download each model and decompress it into noir-kit/assets/props/<name>.glb (read-only calls).
usage: tripo_fetch.py name=task_id [...]   (signed URLs are never printed)"""
import json, os, subprocess, sys, time, urllib.request
sys.argv = [sys.argv[0]] + sys.argv[1:]
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("poll", os.path.join(HERE, "tripo_poll.py"))
src = open(os.path.join(HERE, "tripo_poll.py")).read().split("pending = list(")[0]  # reuse its auth + post()
ns = {}
exec(compile(src, "tripo_poll", "exec"), ns)
post = ns["post"]
PROPS = "/home/user/cines-engine/claude-youtube/noir-kit/assets/props"
jobs = dict(a.split("=", 1) for a in sys.argv[1:])
i, t0 = 100, time.time()


def call(name, args):
    global i
    i += 1
    res = post({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": name, "arguments": args}})
    return res.get("result", {}).get("structuredContent") or {}


while jobs and time.time() - t0 < 1500:
    for name, tid in list(jobs.items()):
        task = call("tripo_get_model_task", {"task_id": tid}).get("task", {})
        st = task.get("status")
        if st in ("submit", "queued", "running", "pending", None):
            continue
        del jobs[name]
        if st != "success":
            print(name, "ENDED", st, json.dumps(task)[:300], flush=True)
            continue
        mid = task["model_ids"][0]
        model = call("tripo_get_model_asset", {"model_id": mid}).get("model", {})
        raw = os.path.join(HERE, "dl", f"{name}.glb")
        os.makedirs(os.path.dirname(raw), exist_ok=True)
        dl = subprocess.run(["curl", "-sS", "--fail", "-o", raw, model["model_url"]], capture_output=True, text=True)
        if dl.returncode:
            print(name, "DOWNLOAD FAILED (model", mid, ")", dl.stderr.strip()[-200:].split("?")[0], flush=True)
            continue
        out = subprocess.run(["node", os.path.join(HERE, "gltftool", "unpack.mjs"), raw, os.path.join(PROPS, f"{name}.glb")],
                             capture_output=True, text=True, cwd=os.path.join(HERE, "gltftool"))
        print(name, "OK model", mid, "task", tid, os.path.getsize(raw) // 1024, "KB;", out.stdout.strip() or out.stderr[-300:], flush=True)
    if jobs:
        time.sleep(20)
print("PENDING" if jobs else "DONE", list(jobs), round(time.time() - t0), "s", flush=True)

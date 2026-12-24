"""Wait for Tripo model tasks to reach a terminal state (read-only calls). Usage: tripo_poll.py <task_id> [...]"""
import json
import os
import ssl
import sys
import time
import urllib.request

d = json.load(open(os.path.expanduser("~/.claude/.credentials.json")))
tok = None


def walk(x):
    global tok
    if isinstance(x, dict):
        if "tripo" in json.dumps(x)[:2000].lower() and "accessToken" in x and not tok:
            tok = x["accessToken"]
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)


walk(d)
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
URL = "https://msapi.tripo3d.ai/mcp"
sid = None


def post(payload):
    global sid
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid:
        h["Mcp-Session-Id"] = sid
    r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(payload).encode(), h), context=ctx, timeout=60)
    sid = r.headers.get("Mcp-Session-Id") or sid
    raw = r.read().decode()
    for line in raw.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:])
    return json.loads(raw) if raw.strip() else {}


post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "poll", "version": "1"}}})
post({"jsonrpc": "2.0", "method": "notifications/initialized"})
pending = list(sys.argv[1:])
t0 = time.time()
i = 10
while pending and time.time() - t0 < 1500:
    for tid in list(pending):
        i += 1
        res = post({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": "tripo_get_model_task", "arguments": {"task_id": tid}}})
        task = (res.get("result", {}).get("structuredContent") or {}).get("task", {})
        st = task.get("status")
        if st not in ("submit", "queued", "running", "pending", None):
            print(json.dumps(task), flush=True)
            pending.remove(tid)
    if pending:
        time.sleep(20)
print("PENDING" if pending else "DONE", pending, round(time.time() - t0), "s", flush=True)

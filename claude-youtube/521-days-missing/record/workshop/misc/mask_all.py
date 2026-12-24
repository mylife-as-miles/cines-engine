"""mask_all.py: every line of the tracked files that holds a private word, shown with the words masked (<kind>), 70 characters to each side."""
import contextlib, io, re, runpy, subprocess, sys
S = "$WORK"; R = "/home/user/cines-engine/"
sys.argv = [S + "/agents/facts/private_words.py"]
with contextlib.redirect_stdout(io.StringIO()): kinds = runpy.run_path(S + "/agents/facts/private_words.py")["kinds"]
P = {k: re.compile(r"(?<![A-Za-z])" + re.escape(w).replace(r"\ ", r"[\s_+%20-]*") + r"(?![A-Za-z])", re.I) for k, w in kinds.items()}
fs = subprocess.run(["git", "ls-files", "claude-youtube"], capture_output=True, text=True, cwd=R).stdout.split("\n"); n = 0
for f in fs:
    if not f or f.rsplit(".", 1)[-1].lower() in ("png", "jpg", "mp4", "wav", "woff2", "ttf", "npz", "m4a", "pdf", "cube"): continue
    try: L = open(R + f, encoding="utf8").read().split("\n")
    except Exception: continue
    for i, l in enumerate(L, 1):
        m0 = [m for p in P.values() for m in p.finditer(l)]
        if not m0: continue
        a, b = max(0, min(m.start() for m in m0) - 70), max(m.end() for m in m0) + 70; q = l[a:b] if b - a < 900 else l[a:a + 900]
        for k, p in P.items(): q = p.sub("<" + k + ">", q)
        n += len(m0); print(f"{f.replace('claude-youtube/521-days-missing/', '')}:{i}: {q}")
print(n)

# Points render.py at the coloured night shots (shots_night.py) for 09-02 .. 09-05; run once, right before their finals.
from pathlib import Path
S = "$WORK"; p = Path("/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/render.py")
s = p.read_text(); line = 'MODULES.update({k: "shots_night" for k in ("v2-09-02", "v2-09-03", "v2-09-04", "v2-09-05")})   # the held night shots, in colour\n'
if line in s: print("MODULES already point 09-02 .. 09-05 at shots_night"); raise SystemExit
Path(S + "/render.real_before_night.py").write_text(s); L = s.splitlines(keepends=True)
first_def = next(i for i, l in enumerate(L) if l.startswith("def ")); last = max(i for i, l in enumerate(L[:first_def]) if l.startswith("MODULES"))
L.insert(last + 1, line); p.write_text("".join(L)); print("MODULES: 09-02 .. 09-05 -> shots_night")

# 06-06 v4 into the real shots_page.py: only the bar_turn section (travelling opening, light sweep, quicker bar, push to 872), from the
# scratch copy; the file as it was is kept in p06/shots_page.real_before_v4.py. Run only when no shots_page or shots_night render runs.
from pathlib import Path
S = "$WORK"
W, R = Path(S + "/night_ws/gfx3/shots_page.py"), Path("/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/shots_page.py")
w, r = W.read_text(), R.read_text()
def sect(s): i = s.index("\ndef bar_turn("); return i, s.index("\ndef ", i + 5)
(wi, wj), (ri, rj) = sect(w), sect(r)
if r[ri:rj] == w[wi:wj]: print("06-06 v4 already in shots_page.py"); raise SystemExit
Path(S + "/p06/shots_page.real_before_v4.py").write_text(r); new = r[:ri] + w[wi:wj] + r[rj:]; R.write_text(new)
print("06-06 v4 in shots_page.py (bar_turn only);", "the file now equals the scratch copy" if new == w else "the rest of the file differs from the scratch copy and is kept")

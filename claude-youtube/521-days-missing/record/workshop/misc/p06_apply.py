# Put the eased 06-06 push into gfx3/shots_page.py (run only when no full-size page shot is rendering): p06_apply.py
from pathlib import Path
p = Path("/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/shots_page.py"); s = p.read_text()
a = """    logd = Track((0, math.log(905.)), (1.55, math.log(868.)), (3.6, math.log(826.)), (dur, math.log(790.)))   # a slow push that never stops
    at = Track((0, (448., -128., 0)), (dur, (418., -142., 0)))"""
b = """    logd = Track((0, math.log(905.)), (1.55, math.log(883.)), (3.4, math.log(876.)), (dur, math.log(872.5)))  # a slow push that eases into a hold and never stops
    at = Track((0, (448., -128., 0)), (3.0, (436., -135.4, 0)), (dur, (434., -142., 0)))                        # "15" and "Utah" keep about 40 px to the frame's edges"""
assert s.count(a) == 1, "06-06 push not found as expected"; p.write_text(s.replace(a, b)); print("06-06 push eased in", p)

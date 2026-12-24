import sys, runpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3")
import shots_page as sp
sp.HAZE_K = float(sys.argv.pop(1))
runpy.run_path("$WORK/p3/still.py", run_name="__main__")

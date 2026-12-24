import sys, json, os
sys.argv = ["assemble.py"]
sys.path.insert(0, "tools")
import assemble as A
A.use_cut("design/edit/cut_v3_8.json") if hasattr(A, "use_cut") else None

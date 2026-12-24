import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
import desert_road_set as st
for p in [(-80,250),(-80,300),(-80,318),(-80,320),(-5.3,496),(-5.5,497),(-60,300),(-100,320)]:
    print(p, float(st.terrain_z(*p)))

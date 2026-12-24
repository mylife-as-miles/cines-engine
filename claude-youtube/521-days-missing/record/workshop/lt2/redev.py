"""redev.py season tag : the states again from the kept 640 px layers"""
import os, sys
S=os.environ["S"]; RT=os.environ["ROOT"]
sys.path[:0]=[RT+"/scenes/stages", RT+"/scenes", RT+"/../noir-kit", S]
import lake_town_light as L
L.redevelop(sys.argv[1], f"{S}/layers/lake_town_year_{sys.argv[1]}_640.npz", f"{S}/y/{sys.argv[2]}.png")

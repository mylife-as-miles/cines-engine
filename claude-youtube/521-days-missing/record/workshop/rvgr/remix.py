"""re-develop a stage's previews from the kept layers with the MIX now in the file (no Blender)"""
import sys,json,subprocess,re
SP="$WORK"
R="/home/user/cines-engine/claude-youtube/521-days-missing"
s=open(R+"/scenes/stages/girl_room.py").read(); a=s.index("GOLD, ROSE, VIOLET ="); b=s.index("HAZE = 0.004"); ns={}; exec(s[a:b],ns)
for c in sys.argv[2:]:
    out=f"{R}/out/stages/girl_room/{sys.argv[1]}_{c}.png"
    r=subprocess.run([sys.executable,SP+"/rvgr/dev.py",f"{SP}/layers/girl_room_{c}_960.npz",out,json.dumps(dict(gains=ns["MIX"][c]))],capture_output=True,text=True); print(r.stdout.strip().split("\n")[-1],r.stderr[-300:])

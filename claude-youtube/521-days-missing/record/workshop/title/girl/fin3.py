"""The three share plates written from the kept layers, step for step as basement_room_share.render and scenes/shoot.py do it."""
import bpy, sys, glob, os, re, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing"; G=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[R+"/scenes/stages",R+"/scenes","/home/user/cines-engine/claude-youtube/noir-kit"]
import numpy as np, light_layers as ll, room_layers as rl, basement_room_share as sh
src=open(R+"/scenes/shoot.py").read(); GRADE=eval("("+re.search(r"GRADE = \((.*?)\)\nCOLD",src,re.S).group(1)+")")
with np.load(glob.glob(G+"/lay_final/share_1600_*.npz")[0]) as z: L={n:z[n].astype(np.float32) for n in z.files}
for name,state in (("share","on"),("share_signal","signal")):
    gains={**sh.MIX, **({} if state=="on" else sh.IN_ORANGE)}
    d=ll.view(rl.mix(L,gains,air=((12,0.05),(45,0.05),(150,0.05))),sh.EXPOSURE); p=f"{R}/out/stages/basement_room/color_{name}.png"; t=f"{G}/f3_{name}.png"; ll.write_png(t,d); rl.report(p,d)
    big=t.replace(".png",".big.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",t,"-vf","scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0",big],check=True)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",big,"-vf",GRADE,p.replace(".png","_graded.png")],check=True)
    subprocess.run(["cp",big,p],check=True); os.remove(big); os.remove(t)

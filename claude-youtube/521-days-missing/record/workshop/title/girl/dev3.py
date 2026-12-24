"""dev3.py -- <layers.npz> <jobs.json> <stem>: the share states developed again exactly as basement_room_share.render does, graded and delivered like the plates."""
import bpy, sys, json, os, re, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path[:0]=[R+"/scenes/stages",R+"/scenes","/home/user/cines-engine/claude-youtube/noir-kit"]
import numpy as np, light_layers as ll, room_layers as rl
src=open(R+"/scenes/shoot.py").read(); GRADE=eval("("+re.search(r"GRADE = \((.*?)\)\nCOLD",src,re.S).group(1)+")")
a=sys.argv[sys.argv.index("--")+1:]
with np.load(a[0]) as z: L={n:z[n].astype(np.float32) for n in z.files}
for k,j in json.load(open(a[1])).items():
    d=ll.view(rl.mix(L,{n:(tuple(v) if isinstance(v,list) else v) for n,v in j.items()},air=((12,0.05),(45,0.05),(150,0.05))),-0.5); p=f"{a[2]}{k}.png"; ll.write_png(p,d)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_graded.png")],check=True); rl.report(p,d)

import subprocess,json,os,sys
SP=os.path.dirname(os.path.abspath(__file__))
N=SP+"/../layers/girl_room_wide_dusk_960.npz"
a=[]
for i,g in enumerate((dict(window=2.0,sky=1.5,fill=1.6,lamp=1.3,hall=.5,spill=1.),dict(window=3.0,sky=1.5,fill=5.0,lamp=2.2,hall=.8,spill=1.),dict(window=2.6,sky=1.5,fill=8.0,lamp=2.6,hall=1.2,spill=1.))):
    a+=[f"{SP}/w{i}.png",json.dumps(dict(gains=g))]
subprocess.run(["python3",SP+"/dev.py",N]+a,check=True)

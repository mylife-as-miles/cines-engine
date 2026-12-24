import sys,json,subprocess
SP="$WORK"
C=dict(GOLD=(1.25,.90,.52),ROSE=(1.12,.76,.98),VIOLET=(.86,.80,1.22),BLUE=(.5,.68,1.6),SKY=(.68,.88,1.45),PEACH=(1.7,.92,.46),W=(1,1,1))
def go(cam,vers,res=960):
    a=[]
    for k,v in vers.items():
        G={n:([c*x[1] for c in (C[x[0]] if isinstance(x[0],str) else x[0])] if isinstance(x,tuple) else x) for n,x in v.items()}
        a+=[f"{SP}/rvgr/{k}.png",json.dumps(dict(gains=G))]
    subprocess.run([sys.executable,SP+"/rvgr/dev.py",f"{SP}/layers/girl_room_{cam}_{res}.npz"]+a)
if __name__=="__main__": go(sys.argv[1],eval("dict("+sys.argv[2]+")"))

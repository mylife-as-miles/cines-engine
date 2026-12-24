"""dev.py <npz> <out.png> <json> ... : light_layers.develop without Blender (AgX from a LUT), graded, luma printed"""
import sys, json, subprocess, os, types
import numpy as np
SP=os.path.dirname(os.path.abspath(__file__))
sys.modules["bpy"]=types.ModuleType("bpy")
sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import light_layers as ll
LUT=np.load(SP+"/agx.npy"); N=LUT.shape[0]
def view(lin,exposure,look=None):
    x=np.log2(np.maximum(lin*2.0**exposure,2.0**-12)); x=np.clip((x+12)/19*(N-1),0,N-1.001).astype(np.float32)
    i=x.astype(np.int32); f=x-i; out=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
                out=out+w[...,None]*LUT[i[...,0]+a,i[...,1]+b,i[...,2]+c]
    return out.astype(np.float32)
ll.view=view
_t=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
_i=_t.index("\nGRADE = (")+1; exec(_t[_i:_t.index("\nCOLD_GRADE =")])
if __name__=="__main__":
    L={k:v.astype(np.float32) for k,v in np.load(sys.argv[1]).items()}
    print({k:(round(float(v.mean()),4),round(float(np.percentile(v[...,0],99.5)),3)) for k,v in L.items()})
    for out,js in zip(sys.argv[2::2],sys.argv[3::2]):
        c=json.loads(js); g=c.pop("gains"); s=c.pop("signal",{}); e=c.pop("exposure",-1.5)
        dg=c.pop("dark_glass",0)
        ll.develop(ll.dark_glass(L,"display",dg) if dg else L,g,e,out,s,**c)
        gr=out.replace(".png","_graded.png")
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",GRADE,gr],check=True)
        raw=subprocess.run(["ffmpeg","-loglevel","error","-i",gr,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        a=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(float); l=a@[.2126,.7152,.0722]
        print(os.path.basename(out),"GRADED mean %.1f p90 %.0f p99 %.0f"%(l.mean(),np.percentile(l,90),np.percentile(l,99)))

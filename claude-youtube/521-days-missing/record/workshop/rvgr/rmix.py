"""rmix.py <prefix> <res> [state ...]: develop relay_void's states from kept layers with the MIX in the file (no Blender)"""
import sys,subprocess,os,numpy as np
SP="$WORK"; sys.path.insert(0,SP+"/rvgr")
import dev; ll=dev.ll
R="/home/user/cines-engine/claude-youtube/521-days-missing"
def ns_of(over=None):
    s=open(R+"/scenes/stages/relay_void.py").read(); ns=dict(np=np)
    def ex(a,b): i=s.index(a); exec(s[i:s.index(b,i)],ns)
    ex("def g(colour, gain):","S = {}"); ex("def seg_lit","def _p("); ex("def air(","def install_hook")
    if over: over(ns)
    return ns
CACHE={}
def go(state,out,res,ns):
    frame="chain" if state.startswith("line") else "phones" if state.startswith("phones") else "phone_one"
    k=state.split("_")[-1]; m=ns["MIX"][frame]; g=ns["g"]
    if frame not in CACHE: CACHE.clear(); CACHE[frame]={a:v.astype(np.float32) for a,v in np.load(f"{SP}/layers/relay_void_{frame}_{res}.npz").items()}
    L=CACHE[frame]; h=next(iter(L.values())).shape[0]
    if frame!="chain": gains=dict(m["gains"]); sig=dict(m["signal"]) if k in("01","on") else {}
    else:
        gains={f"pool{i}":g(ns["POOL"][i],m["on"][i]*(1. if k[i]=="1" else m["standby"])) for i in range(4)}; gains["far"]=m["far"]; gains["laptop"]=m["laptop"] if k[3]=="1" else 0.
        sig={}
        if k[0]=="1": sig.update(display=m["display"],halo=m["halo"])
        for i in range(3):
            if ns["seg_lit"](k,i): sig.update({f"strip{i}":m["strip"][i],f"spill{i}":m["spill"][i]})
    lay=ll.dark_glass(L,"display",m["dark_glass"]) if "dark_glass" in m else L
    ll.develop(lay,gains,-1.5,out,sig,world=ns["air"](m["air"],h),**({"glow":m["glow"]} if "glow" in m else {}))
    gr=out.replace(".png","_graded.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",dev.GRADE,gr],check=True)
    from PIL import Image
    l=np.asarray(Image.open(gr).convert("RGB")).astype(float)@[.2126,.7152,.0722]
    print(state,"GRADED mean %.1f p90 %.0f p99 %.0f"%(l.mean(),np.percentile(l,90),np.percentile(l,99)))
if __name__=="__main__":
    ns=ns_of()
    for st in sys.argv[3:]: go(st,f"{sys.argv[1]}_{st}.png",sys.argv[2],ns)

"""06_05vr: the other player's mother, KSL (h.mp4, container time): two whole passages in their order; python build4.py OUTDIR EQ(0|1)"""
import sys; S="$WORK"
sys.path.insert(0,S+"/agents/voices/work"); sys.dont_write_bytecode=True
src=open(S+"/agents/voices/work/build2.py").read().rsplit("for w in WANT",1)[0].replace("os.path.dirname(os.path.abspath(__file__))",repr(S+"/agents/voices/work"))
ns={"__name__":"b2","__file__":S+"/agents/voices/work/build2.py"}; exec(compile(src,"build2","exec"),ns); ns["SRC"]=S+"/footage/in4"; globals().update({k:v for k,v in ns.items() if not k.startswith("__")})
EQS={"0":[], "1":eval(sys.argv[3]) if len(sys.argv)>3 else []}
H=sosfilt(np.vstack([hp(100)]+EQS[sys.argv[2]]),ns["src"]("h")); n=401*2000; x=np.zeros(n)
lay(x,H,29.902,33.385,29.902,.008,.030)             # She only knew the county that she was in and the city that she was in.
lay(x,H,49.530,62.352,45.675,.010,.024)             # So I started sending her photos ... That's where I'm at.
finish("06_05vr",x,401,target=TARGET-.1,fade_out=.004,ratio=.7,lim=3.5)

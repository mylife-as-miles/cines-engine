# pure numbers: old and new rule agree on the camera side, and the lamp side gets shorter toward the letters
import math,re,sys,numpy as np, types
W=9.9
def load(p):
    s=open(p).read(); a=s.index("def _below_word("); b=s.index("def _pool_view(")
    g=dict(np=np,math=math,word=types.SimpleNamespace(layout=lambda t:(None,W)),WORD_ARTICLES=("THE ARTICLES",.50,(-16.88,-7.3),-50.0),WIDE_EYE=(-20.5,-12.2,1.1),WIDE_AIM=(1.9,7.75,1.1),WEST_LAMP=(-36.0,-5.6))
    exec(s[a:b],g); return g["_below_word"]
E="$WORK/ext/set_before_h7.py"; N="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/house_exterior_set.py"
o,n=load(E),load(N); r=np.random.RandomState(0); x=r.uniform(-34,-5,60000); y=r.uniform(-14,8,60000); k=np.full(len(x),1.0)
ko,kn=o(x,y,k,.6),n(x,y,k,.6); ch=np.abs(ko-kn)>1e-9
print("limited before %d, now %d, raised %d"%((ko<1).sum(),(kn<1).sum(),(kn>ko+1e-9).sum())); print("newly limited area x %.1f..%.1f y %.1f..%.1f"%(x[ch].min(),x[ch].max(),y[ch].min(),y[ch].max()))
for d in (.2,.5,1,2,3): print(d,"m left of the T:",n(np.array([-16.88-W*.25*math.cos(math.radians(-50))-d]),np.array([-7.3-W*.25*math.sin(math.radians(-50))+.2*d]),np.array([1.5]),.6).round(2))

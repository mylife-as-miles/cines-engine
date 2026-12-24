exec(open("$WORK/bsmt/pc_tex.py").read().split('if __name__=="__main__":')[0])
P_=bc.PITCH
class G: rise=.17*P_; rnd=.36*P_; flt=1.25; taper=.13; k=.20*P_; wob=.09; w0,w1=.52,.62
def yarns2(u,v):
    """floats that swell in the middle and narrow where they dive; yarns that wander and change thickness along their length"""
    s,t=u/P_,v/P_
    i0,j0=np.floor(s),np.floor(t)
    # a yarn's own wander (across it), smooth along it
    ws=lambda k,x,a:G.wob*np.sin(x*bc._table(k,a,.55,1.05)+bc._table(k,a+1,0,6.28))+.5*G.wob*np.sin(x*bc._table(k,a+2,1.6,2.4)+bc._table(k,a+3,0,6.28))
    s2,t2=s+ws(i0,t,50),t+ws(j0,s,60); i,j=np.floor(s2),np.floor(t2); fu,fv=s2-i-.5,t2-j-.5
    def way(x):
        x=np.clip(G.flt*np.cos(.5*math.pi*x),-1,1); return x*(1.5-.5*x*x)
    lump=lambda k,x,a:1+.09*np.sin(x*bc._table(k,a,.8,1.5)+bc._table(k,a+1,0,6.28))+.05*np.sin(x*bc._table(k,a+2,2.4,3.6)+bc._table(k,a+3,0,6.28))
    pw,pf=way(t2-1+i),way(s2-3+j)
    def body(f,k,a,b,x,p):
        w=bc._table(k,a,G.w0,G.w1)*lump(k,x,a+70)*(1-G.taper+G.taper*np.clip(.5+.5*p,0,1)*1.35); return G.rnd*np.sqrt(np.maximum(1-(f/w)**2,0))*bc._table(k,b,.88,1.08)
    zw,zf=G.rise*pw+body(fu,i,1,3,t2,pw),G.rise*pf+body(fv,j,2,4,s2,pf)
    d=np.clip(.5+.5*(zw-zf)/G.k,0,1); z=zf+(zw-zf)*d+G.k*d*(1-d); top=zw>zf
    return z-(G.rise+1.08*G.rnd),top,np.where(top,i,j+2000.),np.where(top,fu,fv),np.where(top,t2,s2)
bc.yarns=yarns2; bc.RISE,bc.ROUND=G.rise,G.rnd
def twist(y,n1=None):
    ac,ln=y[3],y[4]; nr=bc._table(y[2],6,0.,9.); a_=np.arcsin(np.clip(ac*1.75,-.98,.98))/math.pi        # round the yarn: -0.5 .. 0.5
    ph=ln/2.7-a_*1.0+nr*3.1; w=.35*(noise(ln*.5,nr,0*ln,1.,1,.5)-.5)
    ply=np.abs(((ph+w)*2)%1-.5)*2                                                                   # 1 in the groove between the plies
    ply=np.clip((ply-.40)/.60,0,1); ply=ply*ply*(3-2*ply)*(.55+.9*np.clip(noise(ln*.4,nr+2.,0*ln,1.,1,.5)-.2,0,.6))
    q=a_*1.6+.36*ln
    f1=noise(q*1.,.20*ln,nr,6.,3,.62); f2=noise(q*1.+.10*np.sin(ln*1.7+nr),.13*ln,nr+4.,13.,2,.7)
    return ply,f1,f2
def nap(u,v,k=0):
    """loose fibres lying any way on the cloth: thin bright lines"""
    out=0*u
    for m,(ang,sc) in enumerate(((.35,900.),(1.45,1050.),(2.5,980.),(-.4,1300.))):
        g=ang+1.1*(noise(u,v,0*u+m,70.,1,.5)-.5)*2; p,q=u*np.cos(g)+v*np.sin(g),-u*np.sin(g)+v*np.cos(g); n=noise(p*.09,q,0*u+m*5.,sc,1,.5); out=np.maximum(out,np.clip(1-np.abs(n-.5)/.030,0,1)*np.clip((noise(p*.5,q*.5,0*u+m*3.,260.,1,.5)-.46)/.12,0,1))
    return out
def new(a,b,u,v,y,al,hgt,N,c,dye):
    ply,f1,f2=twist(y); h=np.clip(1+y[0]/(2*G.rise+G.rnd),0,1); np_=nap(u,v)
    col=mix(dye*1.,c*.82,c*1.18); col=mix(mr(h,.50,.84,.62,0.),col,c*.40)
    col=mix(ply*.30,col,c*.45); col=mix(mr(f1,.30,.50,.45,0.),col,c*.52); col=mix(mr(f1,.52,.70,0.,.42),col,c*1.42); col=mix(mr(f2,.36,.50,.55,0.),col,c*.42); col=mix(mr(f2,.53,.66,0.,.50),col,c*1.6)
    col=mix(np_*.60,col,c*1.7)
    def bh(a,b): u,v,y=place(a,b); p,f,g=twist(y); return -.000055*p+.00020*(f-.5)+.00011*(g-.5)
    return col,bumped(bh,a,b,N,1.)
if __name__=="__main__":
    k=np.array([-.846,.961,.82]); aim=np.array([-.03,-.02,.05]); L=[dict(kind="p",at=k,W=170,rgb=(.84,.93,.86),axis=aim-k,cone=math.radians(16.5),blend=.85),dict(kind="amb",E=.10,rgb=(.8,.8,.55))]; hal=dict(kind="p",at=np.array([0,0,Z+.055]),W=.85,rgb=(1.,.3,.03))
    def go(name,surf,on=True,win=(1660,930,1980,1110),ss=3):
        global SURF; SURF=surf; t=time.time(); w=tuple(v*ss for v in win); r=strips(2560*ss,1440*ss,w,L+([hal] if on else []),dict(floor=1.),1.5 if on else 0.,rows=180,gain=1.12); h_,w_=r.shape[:2]; r=r.reshape(h_//ss,ss,w_//ss,ss,3).mean((1,3)); save(r,name,grade=False); Image.open(S+name).resize((960,540),Image.LANCZOS).save(S+name); print(name,"%.0f s"%(time.time()-t),flush=True)
    go(sys.argv[1] if len(sys.argv)>1 else "s1.png",new)

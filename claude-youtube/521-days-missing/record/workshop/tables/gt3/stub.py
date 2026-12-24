"""Shapes only, without Blender: a z-buffer of the vertices with a plain light."""
import sys, types, time, math
import numpy as np
from PIL import Image
sys.modules['bpy']=types.ModuleType('bpy')
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
sys.path.insert(0,R+'scenes/stages'); sys.dont_write_bytecode=True
import game_table_set as st
class Ob: pass
def fake(name,co,quads,tris,material,attributes):
    o=Ob(); o.co=np.asarray(co,float); o.q=np.asarray(quads).reshape(-1,4); o.t=np.asarray(tris).reshape(-1,3); o.at=attributes; o.location=[0,0,0]; o.rotation_euler=(0,0,0)
    assert o.q.max()<len(co) and (len(o.t)==0 or o.t.max()<len(co)), name
    for k,v in attributes.items(): assert np.asarray(v).size==len(co),(name,k,np.asarray(v).size,len(co))
    assert np.isfinite(o.co).all(),name
    return o
st._mesh=fake
def normals(o):
    n=np.zeros_like(o.co)
    a,b,c,d=(o.co[o.q[:,i]] for i in range(4)); f=np.cross(c-a,d-b)
    for i in range(4): np.add.at(n,o.q[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15)
def shade(obs,loc,aim,lens,W,Hh,light=(-0.5,-0.6,0.65),attr=None,sub=2):
    loc=np.array(loc,float); f=np.array(aim)-loc; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); s=lens/36*W
    L=np.array(light)/np.linalg.norm(light); im=np.zeros((Hh,W,3)); zb=np.full((Hh,W),1e9)
    for o in obs:
        n=normals(o); a=o.rotation_euler[2]; ro=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
        q=o.q; P=o.co@ro.T+np.array(o.location); n=n@ro.T
        ks=[(i+.5)/sub for i in range(sub)]
        for x in ks:
            for y in ks:
                w=[(1-x)*(1-y),x*(1-y),x*y,(1-x)*y]
                p=sum(P[q[:,i]]*w[i] for i in range(4)); m=sum(n[q[:,i]]*w[i] for i in range(4))
                d=p-loc; z=d@f; ok=(z>0.05)&((m*d).sum(1)<0); X=(W/2+s*(d@r)/np.maximum(z,1e-3)).astype(int); Y=(Hh/2-s*(d@u)/np.maximum(z,1e-3)).astype(int)
                ok&=(X>=0)&(X<W)&(Y>=0)&(Y<Hh); X,Y,z,m=X[ok],Y[ok],z[ok],m[ok]
                e=0.10+0.85*np.clip(m@L,0,1)
                c=np.stack([e,e,e],1)
                if attr:
                    for ch,k in enumerate(attr):
                        v=np.asarray(o.at[k]).ravel(); v=sum(v[q[:,i]]*w[i] for i in range(4))[ok]; c[:,ch]=c[:,ch]*0.5+0.5*v
                od=np.argsort(-z); X,Y,z,c=X[od],Y[od],z[od],c[od]
                k=z<zb[Y,X]; zb[Y[k],X[k]]=z[k]; im[Y[k],X[k]]=c[k]
    return (np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)
if __name__=='__main__':
    t=time.time(); f=[st.figure('f',(-0.52+0.26*i,0.0),31*s+5,None,turn=47*s) for i,s in enumerate((7,6,4,5,3))]; print('figures',time.time()-t,len(f[0].co))
    A=shade(f,(0,-1.6,0.26),(0,0,0.20),42,1400,560,sub=2); B=A[:2]
    Image.fromarray(np.vstack([A,B])).save('s_fig.png')
    import sys as _s; _s.exit() if len(_s.argv)>1 else None
    t=time.time(); b=[st.block(i,None) for i in (6,7)]+[st.disc(None)]; print('slab',time.time()-t)
    g=[st.figure('f',st.polar(st.RING_R,36*i),31*i+5,None,turn=47*i) for i in (6,7)]
    Image.fromarray(shade(b+g,st.polar(1.5,244,0.35),st.polar(0.6,234,0.1),45,1200,675,light=(0.8,0.3,0.35))).save('s_slab.png')

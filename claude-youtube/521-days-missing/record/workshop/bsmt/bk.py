import sys; S="$WORK/bsmt/"; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/"
sys.path[:0]=[S,S+"new",R+"../../noir-kit",R+"stages"]
import bpy, numpy as np, math, subprocess
import setkit as sk; sk.reset()
import basement_room_mats as mt, basement_room_set as st, light_layers as ll
from cam import Cam
bpy.data.materials.new("w"); mt.M["wool"]=bpy.data.materials["w"]
ob=st.blanket(); at=st.blanket_world(*st.PHONE_LOCAL); print("rest",st._top_z(at)+.008-.0008,"DISPLAY_Z",st.DISPLAY_Z)
dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); M=np.array(e.matrix_world)
V=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; print("z max",V[:,2].max())
I=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get("vertices",I); I=I.reshape(-1,3); L=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get("loops",L); L=L.reshape(-1,3)
uv=np.empty(len(m.loops)*2,np.float32); m.uv_layers["UVMap"].data.foreach_get("uv",uv); uv=uv.reshape(-1,2)
A=V[I]; r=np.random.rand(len(I)*7,2); j=np.repeat(np.arange(len(I)),7); q=np.sqrt(r[:,:1]); w=np.concatenate([1-q,q*(1-r[:,1:]),q*r[:,1:]],1)
P=(A[j]*w[:,:,None]).sum(1); vn=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("normal",vn); vn=vn.reshape(-1,3)@M[:3,:3].T; N=(vn[I][j]*w[:,:,None]).sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True); v=(uv[L][j]*w[:,:,None]).sum(1)[:,1]
end=np.minimum(v,2-v); red=np.max([np.abs(end-a)<h for a,h in mt.STRIPES],0); alb=np.where(red[:,None],(.31,.045,.034),(.47,.25,.057))
def occl(D):  # sun-like visibility along direction D (toward the light)
    D=np.array(D)/np.linalg.norm(D); a=np.cross(D,(0,0,1.)); a/=np.linalg.norm(a); b=np.cross(D,a); X=((P@a+5)/.004).astype(int); Y=((P@b+5)/.004).astype(int); d=P@D; k=X*4000+Y; z=np.full(k.max()+1,-9e9); np.maximum.at(z,k,d); return d>=z[k]-.006
def sun(D,I,rgb): D=np.array(D,float)/np.linalg.norm(D); return (I*np.clip(N@D,0,1)*occl(D))[:,None]*np.array(rgb)
MO=(.62,.86,.92)
E=sun((-(math.sin(math.radians(-32))*math.cos(math.radians(57))),-math.cos(math.radians(57))*math.cos(math.radians(-32)),math.sin(math.radians(57))),2.2,MO)+sun((.4,-.6,1.2),.35,(.5,.83,.9))+sun((.8,.9,1.4),.16,(.55,.86,.86))+np.array([.03,.045,.045])
rad=E*alb/np.pi*1.6
def splat(cam,crop,name,zoom):
    q=cam.p(P)*[960*zoom,540*zoom]; z=(P-cam.C)@cam.f; x0,y0,x1,y1=[int(t*zoom) for t in crop]; W,H=x1-x0,y1-y0; keep=np.einsum("ij,ij->i",N,cam.C-P)>0
    im=np.tile(np.array([.02,.045,.045]),(W*H,1)); o=np.argsort(-z[keep]); X=q[keep][o]; R_=rad[keep][o]; KK=[];RR=[];OO=[]
    for dx in range(2):
        for dy in range(2):
            i=X[:,0].astype(int)-x0+dx; jj=X[:,1].astype(int)-y0+dy; g=(i>=0)&(jj>=0)&(i<W)&(jj<H); KK.append((jj*W+i)[g]); RR.append(R_[g]); OO.append(np.nonzero(g)[0])
    K=np.concatenate(KK);Q=np.concatenate(RR);O=np.argsort(np.concatenate(OO),kind="stable"); im[K[O]]=Q[O]; ll.write_png(S+name,ll.view(im.reshape(H,W,3).astype(np.float32),-.75))
splat(Cam((-.35,1.0,.85),(-2.55,-1.45,.92),22.5),(420,400,630,500),"bk1.png",5)
C=lambda az,d,h:(math.sin(math.radians(az))*d,-math.cos(math.radians(az))*d,h)
splat(Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35),(640,370,850,430),"bk2.png",5)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",S+"bk1.png","-i",S+"bk2.png","-filter_complex","vstack",S+"bk.png"])

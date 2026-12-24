# quick look at a grown hair without the render lock: numpy splat of strands + collider points, orthographic
# splat.py <blend> <cid> <out.png> yaw,yaw...
import bpy,sys,numpy as np
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast')
sys.path.insert(0,'$WORK/hairwork')
f,cid,out,yaws=sys.argv[-4:]
if cid=='teen': assert all(140<=float(y.split('@')[0])%360<=220 for y in yaws.split(',')),'the teen is plotted from behind only'
bpy.ops.wm.open_mainfile(filepath=f)
import hair
o=bpy.data.objects[cid+'_hair'];n=len(o.data.curves);P=np.empty(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',P)
P=hair.apply(np.array(o.matrix_world),P.reshape(-1,3).astype(float));K=len(P)//n;P=P.reshape(n,K,3)[::3]
body=bpy.data.objects[cid+'_Fitted_body'];arm=bpy.data.objects[cid+'_rig']
H=np.array((arm.matrix_world@arm.pose.bones['head'].matrix).translation)
V,T=hair.soup([body]+hair.default_colliders(cid,body));nb=len(hair.soup([body])[0])
A=V[T[:,0]];B=V[T[:,1]];C=V[T[:,2]]
near=(np.abs((A-H)[:,:2])<.5).all(1)&(A[:,2]>H[2]-.6);A,B,C=A[near],B[near],C[near];SK=(T[near,0]<nb)
rng=np.random.default_rng(1);ar=np.linalg.norm(np.cross(B-A,C-A),axis=1);i=rng.choice(len(A),1500000,p=ar/ar.sum());r1=np.sqrt(rng.random(len(i)))[:,None];r2=rng.random(len(i))[:,None]
S=A[i]*(1-r1)+B[i]*r1*(1-r2)+C[i]*r1*r2;N=hair.unit(np.cross(B-A,C-A))[i]
t=np.linspace(0,1,K*8);j=np.minimum((t*(K-1)).astype(int),K-2);u=(t*(K-1)-j)[None,:,None]
Q=P[:,j]*(1-u)+P[:,j+1]*u;D=hair.unit(P[:,j+1]-P[:,j]);jit=rng.uniform(.55,1.25,(len(P),1))
W=620;ims=[]
for y in yaws.split(','):
    y,e=(list(map(float,y.split('@')))+[0])[:2];a,e=np.radians(y),np.radians(e);d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);x=np.array([np.cos(a),np.sin(a),0]);z=np.cross(d,x)*1.;z*=np.sign(z[2])
    im=np.full((W,W,3),.92);zb=np.full(W*W,-9.);fl=im.reshape(-1,3)
    for p,c in ((S,None),(Q.reshape(-1,3),1)):
        q=p-H;px=(q@x/.26+.5)*W;py=(.5-(q@z-.05)/.26)*W;dep=q@d
        L=hair.unit(d+x*.5+z*.8)
        if c is None: s=np.abs(N@L);col=np.where(SK[i][:,None],np.stack([.6+.4*s,.2+.2*s,.2+.2*s],1),np.stack([.35+.4*s,.38+.4*s,.42+.42*s],1))
        else:
            s=np.sqrt(1-np.clip((D@hair.unit(L+d)),-1,1)**2)**14;s=(s*.75+.1)*jit;s=s.reshape(-1);col=np.stack([s+.03,s*.85+.02,s*.7],1)
        ok=(px>=0)&(px<W)&(py>=0)&(py<W);k=(py[ok].astype(int)*W+px[ok].astype(int));dd=dep[ok];cc=col[ok]
        o_=np.argsort(dd);np.maximum.at(zb,k,dd);win=dd>=zb[k]-1e-9;fl[k[win]]=np.clip(cc[win],0,1)
    ims.append(im)
J=np.concatenate(ims,1)[::-1]
R=np.ones((*J.shape[:2],4),np.float32);R[...,:3]=J;im=bpy.data.images.new('o',R.shape[1],R.shape[0]);im.pixels.foreach_set(R.ravel());im.filepath_raw=out;im.file_format='PNG';im.save()

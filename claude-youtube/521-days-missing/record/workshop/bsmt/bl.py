import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; S="$WORK/bsmt/"
sys.path[:0]=[R+"/../../noir-kit",R,R+"/stages",S]
import bpy, math, numpy as np, basement_room_set as st, basement_room as br
step=.0026; nu,nv=int(1.4/step),int(2/step)
U,V=np.meshgrid(np.linspace(0,1.4,nu),np.linspace(0,2,nv),indexing="ij")
X,Y,Z=st.folded(U.ravel(),V.ravel()); a=math.radians(st.BLANKET[2]); x,y=X-.35,Y-.5
P=np.stack([st.BLANKET[0]+x*math.cos(a)-y*math.sin(a),st.BLANKET[1]+x*math.sin(a)+y*math.cos(a),Z],1).reshape(nu,nv,3)
print("z range",Z.min(),Z.max(),"x",X.min(),X.max(),"y",Y.min(),Y.max())
q=np.hypot(X-st.PHONE_LOCAL[0],Y-st.PHONE_LOCAL[1])<.05; print("phone top z",Z[q].max(),Z[q&(Z>.015)].min())
N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
np.savez(S+"bl.npz",P=P,N=N,ploc=np.array(br.CAMERAS["phone"]["loc"]),paim=np.array(br.CAMERAS["phone"]["aim"]),wloc=np.array(br.CAMERAS["wall"]["loc"]))

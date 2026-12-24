import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; S="$WORK/bsmt/"
sys.path[:0]=[R+"/../../noir-kit",R,S+"new"]
import bpy, math, numpy as np, basement_room_set as st
flat=(2-3*math.pi*st.ROLL/2)/4; tn=math.pi*st.ROLL/2
us=st._finer(1.4,[.7],.0011,.0006,.013); vs=st._finer(2.0,[flat+tn/2+k*(flat+tn) for k in range(3)],.0011,.0008,.026)
U,V=np.meshgrid(us,vs,indexing="ij"); X,Y,Z=st.folded(U.ravel(),V.ravel()); a=math.radians(st.BLANKET[2]); x,y=X-st.FOOT[0]/2,Y-st.FOOT[1]/2
P=np.stack([st.BLANKET[0]+x*math.cos(a)-y*math.sin(a),st.BLANKET[1]+x*math.sin(a)+y*math.cos(a),Z],1).reshape(len(us),len(vs),3)
N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
q=np.hypot(X-st.PHONE_LOCAL[0],Y-st.PHONE_LOCAL[1])<.05; print("z",Z.min(),Z.max(),"under phone",np.percentile(Z[q],99.5),"x",X.min(),X.max(),"y",Y.min(),Y.max(),P.shape)
np.savez(S+"bl.npz",P=P.reshape(-1,3).astype(np.float32),N=N.reshape(-1,3).astype(np.float32),at=np.array(st.blanket_world(*st.PHONE_LOCAL,float(np.percentile(Z[q],99.5)))))

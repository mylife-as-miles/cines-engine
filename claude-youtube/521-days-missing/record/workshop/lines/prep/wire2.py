import sys; W='$WORK/lines'; src=open(W+'/prep/wire.py').read()
src=src[:src.index("src=open(")]+"ns=L.__dict__; Call,ROOMS=ns['Call'],ns['ROOMS']\n"+src[src.index("K=Call("):]
src=src.replace("C,hw,A,b,he,on=K.print_(i,t)","C,hw,A,b,he,on,bn,pg=K.print_(i,t)").replace("S=L.spline(P,n); p,z=pr(S)","S,kk=L.thread(P,n); p,z=pr(S[:,:3]); hd=K.light(t,S[-1,3],S[-1,3],kk)[1] if len(kk)>14 else 99").replace("if z[a]>.05 and z[a+1]>.05:","if z[a]>.05 and z[a+1]>.05 and S[a,3]<hd:")
exec(src)

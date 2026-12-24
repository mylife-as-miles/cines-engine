import sys
which=sys.argv[1]
src=open("$WORK/bsmt/"+("pc_tex.py" if which=="old" else "pc_tex2.py")).read().rsplit('if __name__=="__main__":',1)[0]
if which=="old":
    import types,importlib.util; sys.modules["bpy"]=types.ModuleType("bpy"); sys.path.insert(0,"$WORK/bsmt/new"); sp=importlib.util.spec_from_file_location("basement_room_close","$WORK/bsmt/close_before_yarn.py"); m=importlib.util.module_from_spec(sp); sys.modules["basement_room_close"]=m; sp.loader.exec_module(m)
exec(src)
import numpy as np
r=np.random.RandomState(3); u=r.uniform(.05,.13,(300,300)); v=r.uniform(-.05,.03,(300,300)); y=bc.yarns(u,v); c=np.array((.5,.262,.058)); dye=bc._table(y[2],5,0,1); h=np.clip(1+y[0]/(2*bc.RISE+bc.ROUND),0,1)
if which=="old": col,_=old(None,None,u,v,y,None,h,0,c,dye)
else:
    np.set_printoptions(precision=4); N=np.zeros(u.shape+(3,)); N[...,2]=1; bumped=lambda *a:N; col,_=new(None,None,u,v,y,None,h,N,c,dye)
print(which,"mean albedo",col.mean((0,1)).round(4),"sd of red %.3f"%col[...,0].std(),"height 5/50/95 %",np.percentile(h,[5,50,95]).round(3))

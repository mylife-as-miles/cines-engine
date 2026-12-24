import numpy as np, itertools
WD={'date':13.77,'i':14.61,'t':23.62,'e':23.58}
def cam(loc,aim,lens):
    o=np.array(loc,float); f=np.array(aim,float)-o; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); F=lens/36*1920
    def P(p):
        d=np.array(p,float)-o; z=d@f; return 960+d@r/z*F, 540-d@u/z*F, z
    return P
def rep(loc,aim,lens,xt=-3.0,zt=5.0,h1=.575,h2=.335,steps=(.69,.495,.495),y=7.25,verbose=True):
    P=cam(loc,aim,lens); rows=[('date',h1)]+[(k,h2) for k in ('i','t','e')]; b=zt-h1; out=[]
    for i,(k,h) in enumerate(rows):
        if i: b-=steps[i-1]
        w=WD[k]*h; a=P((xt,y,b)); c=P((xt+w,y,b)); a2=P((xt,y,b+h)); c2=P((xt+w,y,b+h)); out.append((k,round(xt+w,2),round(b,2),[round(a[0]),round(a2[1]),round(a[1])],[round(c[0]),round(c2[1]),round(c[1])],'cap L %.0f R %.0f'%(a[1]-a2[1],c[1]-c2[1])))
    if verbose:
        print('cam',loc,aim,lens)
        for o in out: print('  ',o)
        for n,p in dict(wall_top_l=(-6,7.33,5.3),wall_top_r=(5.25,7.33,5.3),rail_l=(-3,7.25,2.5),rail_r=(6,7.25,2.5),corner=(6,7.33,3),casing_far=(6,4.95,3),casing_near=(6,3.05,3),win_top=(6,3.15,4.7),win_bot=(6,3.15,1.4),win1_far=(6,2.45,3),bench_l=(-2.5,4.6,1.43),bench_r=(2.5,4.6,1.43),chair_top=(0,5.9,1.97),bar=(0,-2.3,.95),pew=(-1.85,-3.8,.915),pew2=(-1.85,-4.9,.915)).items():
            q=P(p); print('   ',n,[round(q[0]),round(q[1])],end='')
        print()
    return out

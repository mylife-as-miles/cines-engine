exec(open('m2.py').read().split("W,Hh=210.,297.")[0])
W,Hh=210.,297.
Hs={}
for pg in J['pages']:
    C=[pg['corners'][k] for k in order]; Hs[pg['sheet']]=H([(0,0),(W,0),(W,Hh),(0,Hh)],C)
def rgbat(A,p): return np.array([bil(A[...,c],*p) for c in range(3)])
print('raw chroma across both sheets at mid-height (u mm, luma, r/g, b/g):')
for s in Hs:
    for u in (8,50,105,160,202):
        p=ap(Hs[s],(u,148.5)); c=rgbat(raw,p); g=rgbat(gr,p)
        print(' %-15s u=%3d raw L %.1f r/g %.3f b/g %.3f | graded %s R-B %.1f'%(s,u,lum(c),c[0]/c[1],c[2]/c[1],g.round(0),g[0]-g[2]))
# matched-luma comparison: raw pixels in luma band 180-190 on each sheet
for s in Hs:
    pts=[ap(Hs[s],(u,v)) for u in np.linspace(5,205,41) for v in np.linspace(5,292,58)]
    cs=np.array([rgbat(raw,p) for p in pts]); L=lum(cs); m=(L>178)&(L<190)
    print(s,'raw luma 178-190 n=%d  r/g %.3f b/g %.3f'%(m.sum(),(cs[m,0]/cs[m,1]).mean(),(cs[m,2]/cs[m,1]).mean()))
# contact: wood luma just outside each edge vs 8-12mm out (raw)
for s in Hs:
    Hm=Hs[s]
    for e,fn in {'head':lambda t,d:(t,-d),'right':lambda t,d:(W+d,t*Hh/W),'foot':lambda t,d:(t,Hh+d),'left':lambda t,d:(-d,t*Hh/W)}.items():
        near=[];far=[];paper=[]
        for t in np.linspace(0.1,0.9,9)*W:
            near.append(bil(Lr,*ap(Hm,fn(t,1.0)))); far.append(np.mean([bil(Lr,*ap(Hm,fn(t,d))) for d in (8,10,12)])); paper.append(bil(Lr,*ap(Hm,fn(t,-10))))
        near=np.array(near);far=np.array(far);paper=np.array(paper)
        print(' %s %-5s wood 1mm/10mm %.2f-%.2f  paper:wood(10mm) %.1f-%.1f'%(s,e,(near/far).min(),(near/far).max(),(paper/far).min(),(paper/far).max()))

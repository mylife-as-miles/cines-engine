import numpy as np, sys
from PIL import Image
S=sys.argv[1]; O=sys.argv[2]; r=np.load(S+'ramp2.npz'); B=3
def core(n):
    m=n>1; c=m.copy()
    for y in range(m.shape[0]):
        k=np.where(m[y])[0]
        if len(k): c[y]&=(np.arange(m.shape[1])>k.min()+6)&(np.arange(m.shape[1])<k.max()-6)
    return c
z=np.load(S+'hc_parent.npz'); a=np.asarray(Image.open(O+'c1_parent.png').convert('RGB')).astype(float)
L=np.interp(a[...,0],r['D'][:,0],r['S']).reshape(180,3,320,3).mean((1,3)); W=dict(h_lamp=48,h_end=60,h_back=34,h_fill=9,h_top=13,h_rim=60,h_hair=9)
P={k:z[k][:180,:320,0]*W[k] for k in W}; T=sum(P.values()); q=core(z['n'][:180,:320]); print('parent corr',np.corrcoef(T[q],L[q])[0,1].round(2),'c1 mean %.3f predicted %.3f'%(L[q].mean(),T[q].mean()))
for y in range(15,62,4):
    k=q[y:y+4]
    if k.sum()>6: print('  y',y*B,'c1 %.3f'%L[y:y+4][k].mean(),'pred %.3f'%T[y:y+4][k].mean(),{n:round(float(v[y:y+4][k].mean()),3) for n,v in P.items() if v[y:y+4][k].mean()>.004})
z=np.load(S+'hc_parent_call.npz'); q=core(z['n'][:180,:320]); print('parent_call, mean red per watt x1000 down the head')
for y in range(33,88,5):
    k=q[y:y+5]
    if k.sum()>6: print('  y',y*B,{n:round(float(z[n][:180,:320][y:y+5][k][...,0].mean()*1000),2) for n in ('k_hair','t_a','t_b','t_c','t_d','t_e','t_f') if n in z.files})

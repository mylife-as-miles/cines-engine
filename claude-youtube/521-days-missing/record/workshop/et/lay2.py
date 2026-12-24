from plan import *
def unproj(cam, fx, fy, z=TOP):
    loc=np.array(cam['loc']); aim=np.array(cam['aim']); f=aim-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=cam['lens']/36
    d=f+r*(fx-0.5)/k+u*(0.5-fy)/(k*16/9); t=(z-loc[2])/d[2]; return tuple(np.round(loc+t*d,3))
A4=(0.21,0.297)
PAGE=(0.03,-0.27,-4)
L=dict(
 page_main=('r',PAGE[:2],A4,PAGE[2]),
 pen=('s',(0.205,-0.35),0.143,77),
 pencil=('s',(0.262,-0.405),0.175,93),
 page_b=('r',(0.32,-0.235),A4,4),
 folder=('r',(0.585,-0.13),(0.24,0.315),-8),
 page_c=('r',(0.47,-0.175),A4,21),
 stack=('r',(0.20,0.06),A4,173),
 box=('r',(0.75,0.04),(0.255,0.33),3),
 mug=('c',(0.66,-0.40),0.0425),
 lampbase=('c',(-0.53,0.10),0.09),
)
LP=dict(page_main=L['page_main'], pen=L['pen'], stack_p=('r',(0.50,0.035),A4,-13))
def items(L, z=TOP):
    out=[]
    for k,v in L.items():
        if v[0]=='r': out.append((k,rect(v[1],*v[2],v[3]),(220,220,220)))
        elif v[0]=='s': out.append((k,seg(v[1],v[2],v[3]),(120,200,255)))
        else: out.append((k,circ(v[1],v[2]),(255,200,120)))
    return out
_PAGE_AIM=(0.062,-0.279,TOP)
cams=dict(
 overhead=dict(loc=(0.16,-0.28,TOP+2.6),aim=(0.16,-0.2795,TOP),lens=75),
 page=dict(loc=orbit(_PAGE_AIM,0.94,72,1.5),aim=_PAGE_AIM,lens=50),
 page_foot=dict(loc=orbit((0.035,-0.432,TOP-0.004),0.56,36,8),aim=(0.035,-0.432+0.0,TOP-0.004+0.03),lens=60),
)
for n,c in cams.items():
    it=items(LP if n=='page' else L)
    it.append(('lamphead',seg((-0.53+0.85*0.1,0.10-0.53*0.1),0.2,-32,TOP+0.42),(255,120,120)))
    it.append(('front',[(-1,-0.525,TOP),(1,-0.525,TOP)],(255,80,80)))
    draw(c,it,f'plan_{n}.png')
    print(n,'frame corners on table TL TR BR BL', [unproj(c,*q) for q in ((0,0),(1,0),(1,1),(0,1))])

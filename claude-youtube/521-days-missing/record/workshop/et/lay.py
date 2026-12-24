from plan import *
A4=(0.21,0.297)
PAGE=(0.03,-0.27,-4)
L=dict(
 page_main=('r',PAGE[:2],A4,PAGE[2]),
 pen=('s',(0.19,-0.35),0.143,77),
 pencil=('s',(0.245,-0.37),0.175,93),
 page_b=('r',(0.30,-0.245),A4,3),
 page_c=('r',(0.43,-0.15),A4,19),
 folder=('r',(0.53,-0.04),(0.24,0.315),-7),
 stack=('r',(0.20,0.07),A4,-6),
 box=('r',(0.74,0.03),(0.255,0.33),4),
 mug=('c',(0.66,-0.33),0.0425),
 lampbase=('c',(-0.53,0.10),0.09),
 table=('r',(0,0),(2.2,1.05),0),
)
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
import sys
for n,c in cams.items():
    it=items(L)
    it.append(('lamphead',seg((-0.53+0.85*0.1,0.10-0.53*0.1),0.2,-32,TOP+0.42),(255,120,120)))
    it.append(('front',[(-1,-0.525,TOP),(1,-0.525,TOP)],(255,80,80)))
    draw(c,it,f'plan_{n}.png')
    print(n, 'page corners', [tuple(round(x,3) for x in proj(c,p)) for p in rect(PAGE[:2],*A4,PAGE[2])])
    print(n, 'front edge y', [round(proj(c,(x,-0.525,TOP))[1],3) for x in (-0.1,0.03,0.15)])

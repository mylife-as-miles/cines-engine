import json,math
S="$WORK/ext/"
d=json.load(open(S+"outl.json"))
def rdp(p,e):
    if len(p)<3: return p
    a,b=p[0],p[-1]; L=math.hypot(b[0]-a[0],b[1]-a[1])
    m,k=0,0
    for i in range(1,len(p)-1):
        if L<1e-9: q=math.hypot(p[i][0]-a[0],p[i][1]-a[1])
        else: q=abs((b[0]-a[0])*(a[1]-p[i][1])-(a[0]-p[i][0])*(b[1]-a[1]))/L
        if q>m: m,k=q,i
    return [a,b] if m<e else rdp(p[:k+1],e)[:-1]+rdp(p[k:],e)
def closed(p,e):
    j=max(range(len(p)),key=lambda i:math.hypot(p[i][0]-p[0][0],p[i][1]-p[0][1]))
    return rdp(p[:j+1],e)[:-1]+rdp(p[j:]+[p[0]],e)[:-1]
g={}
for c,(adv,cs) in d["g"].items():
    g[c]=(adv,[closed([tuple(q) for q in k],.0016) for k in cs]); print(c,adv,[len(k) for k in g[c][1]])
json.dump(dict(space=d["space"],g=g),open(S+"outl_s.json","w"))
from PIL import Image,ImageDraw
im=Image.new("L",(1600,560),30); dr=ImageDraw.Draw(im)
y=180
for w in ("ONTARIO, OREGON","THE ARTICLES","OCTOBER 2026"):
    x=20
    for c in w:
        if c==" ": x+=d["space"]*100; continue
        for i,k in enumerate(g[c][1]):
            ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(k,k[1:]+k[:1]))
            dr.polygon([(x+q[0]*100,y-q[1]*100) for q in k],fill=230 if ar<0 else 30)
        x+=g[c][0]*100
    y+=160
im.save(S+"word.png")

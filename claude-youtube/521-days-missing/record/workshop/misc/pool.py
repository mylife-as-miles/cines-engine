import numpy as np, math, sys
BULB=np.array([0,0.072,0.408]); AX=np.array([0,0.68,-0.73]); AX/=np.linalg.norm(AX)
def rot(v,t):
    c,s=math.cos(t),math.sin(t); return np.array([v[0]*c-v[1]*s, v[0]*s+v[1]*c, v[2]])
def E(mark, p, size=58, blend=0.6):
    x,y,t=mark; t=math.radians(t)
    b=rot(BULB,t)+np.array([x,y,0]); a=rot(AX,t)
    d=np.array([p[0],p[1],0])-b; L=np.linalg.norm(d); u=d/L
    ch=math.cos(math.radians(size/2)); sm=1/((1-ch)*blend)
    s=np.clip((u@a-ch)*sm,0,1); s=s*s*(3-2*s)
    return s*(-u[2])/L**2
def page_corners(c,turn,w=0.21,h=0.297):
    t=math.radians(turn); out=[]
    for sx,sy in ((-1,1),(1,1),(1,-1),(-1,-1)):
        out.append((c[0]+ (sx*w/2)*math.cos(t)-(sy*h/2)*math.sin(t), c[1]+(sx*w/2)*math.sin(t)+(sy*h/2)*math.cos(t)))
    return out
for mark,size,blend in [((-0.30,-0.03,-126),58,0.6),((-0.36,0.015,-126),58,0.8),((-0.38,0.03,-126),64,0.8),((-0.40,0.045,-126),64,0.8),((-0.52,0.10,-121),64,0.8)]:
    cs=page_corners((0.03,-0.27),-4)
    inset=[(0.85*(q[0]-0.03)+0.03, 0.85*(q[1]+0.27)-0.27) for q in cs]
    e=[E(mark,q,size,blend) for q in inset]; ec=E(mark,(0.03,-0.27),size,blend)
    print(mark,size,blend,'TL TR BR BL C', [round(v/e[0],2) for v in e], round(ec/e[0],2), 'abs TL', round(e[0],2))
print('---')
for mark,size,blend in [((-0.36,0.015,-131),64,0.8),((-0.38,0.03,-133),64,0.8),((-0.40,0.0,-128),64,0.85),((-0.42,0.02,-130),70,0.85),((-0.36,0.03,-135),64,0.8)]:
    cs=page_corners((0.03,-0.27),-4)
    inset=[(0.85*(q[0]-0.03)+0.03, 0.85*(q[1]+0.27)-0.27) for q in cs]
    e=[E(mark,q,size,blend) for q in inset]; ec=E(mark,(0.03,-0.27),size,blend)
    # pool edge: where intensity falls to 10% along -x from page centre row
    xs=np.linspace(-0.6,0.03,200); prof=[E(mark,(x,-0.27),size,blend) for x in xs]
    mx=max(prof); edge=[x for x,v in zip(xs,prof) if v>0.1*mx][0]; half=[x for x,v in zip(xs,prof) if v>0.5*mx][0]
    print(mark,size,blend,'TL TR BR BL C', [round(float(v/e[0]),2) for v in e], round(float(ec/e[0]),2), 'abs TL', round(float(e[0]),2), 'edge10%',round(float(edge),2),'edge50%',round(float(half),2))

import numpy as np, math
exec(open('proj.py').read().split("for nm,c")[0])
p,f=cam((2.12,3.53,1.92),(1.458,4.942,1.105),48)
for dy in (0.15,-0.15):
    xs=[];ys=[]
    for i in range(5):
        cx,cy,rot=1.30+0.15+i*0.001, 4.15+0.34+0.002*i+dy, 0.12+0.029*i
        for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            lx,ly=sx*(0.22+0.003*i)/2, sy*0.075
            x,y,z=p((cx+lx*math.cos(rot)-ly*math.sin(rot), cy+lx*math.sin(rot)+ly*math.cos(rot), 0.905+0.0022*i))
            xs.append(x);ys.append(y)
    print('dy %+.2f: x %.0f-%.0f, min screen y %.0f'%(dy,min(xs),max(xs),min(ys)))

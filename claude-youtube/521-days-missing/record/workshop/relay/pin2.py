import sys
from pin import proj
pts = {"P0":(0,0,0),"P1":(1.2,0,0),"P1top":(1.2,0,0.23),"P2":(2.4,0,0),"P2top":(2.4,0,0.06),"P3":(3.6,0,0),"P3top":(3.6,0,0.22)}
for cam,aim,lens,keys in eval(sys.argv[1]):
    print(cam,aim,lens)
    for k in keys:
        x,y,z=proj(cam,aim,lens,pts[k]); print("  ",k,round(x),round(y),round(z,2))

import sys
from pin import proj
pts = {"hs_a":(2.31,-0.099,0.0),"hs_b":(2.463,0.031,0.027),"hs_c":(2.38,-0.035,0.0),"base_a":(2.412,0.107,0.0),"base_b":(2.539,0.241,0.057),"base_c":(2.539,0.107,0.0),"base_d":(2.412,0.241,0.057),
"P0":(0,0,0),"P1":(1.2,0,0),"P1top":(1.2,0,0.23),"lid_l":(3.45,0.17,0.25),"lid_r":(3.45,-0.17,0.25),"lid_lb":(3.47,0.17,0.03),"kb_front":(3.82,-0.17,0.0),"kb_front2":(3.82,0.17,0.0)}
for cam,aim,lens,keys in eval(sys.argv[1]):
    print(cam,aim,lens)
    for k in keys:
        x,y,z=proj(cam,aim,lens,pts[k]); print("  ",k,round(x),round(y),round(z,2))

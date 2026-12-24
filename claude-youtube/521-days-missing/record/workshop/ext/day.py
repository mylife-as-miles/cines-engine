import sys; sys.path.insert(0,sys.path[0])
import numpy as np
from look import fwd
def show(tag,rgb):
    o=fwd(rgb); l=o@np.array([.2126,.7152,.0722]); return f"#{int(o[0]):02x}{int(o[1]):02x}{int(o[2]):02x} {l:3.0f}"
P=dict(siding=(.74,.54,.20),trim=(.78,.70,.52),door=(.36,.065,.030),found=(.20,.27,.22),dirt=(.34,.19,.095),straw=(.62,.42,.14),sage=(.26,.31,.21),rabbit=(.66,.42,.05),roof=(.16,.11,.085),asph=(.055,.062,.080),hill=(.22,.13,.10))
def table(sun,cosw,sky,tag):
    sun,sky=np.array(sun),np.array(sky)
    print(tag); 
    for k,a in P.items():
        a=np.array(a); print(f"  {k:8s} sun {show('',a*(sun*cosw+sky))}  low {show('',a*(sun*.3+sky))}  shade {show('',a*sky)}")
table((2.4,1.62,.88),.7,(.16,.30,.62),"day A")
table((1.7,1.12,.58),.7,(.10,.20,.46),"day B")
table((.17,.185,.20),.7,(.012,.035,.065),"night A")
table((.24,.25,.25),.7,(.012,.04,.075),"night B")

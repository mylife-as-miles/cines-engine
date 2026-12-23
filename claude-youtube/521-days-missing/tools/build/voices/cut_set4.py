"""06_05vr: the other player's mother, KSL (h.mp4, container time): two whole passages in their order; CLIPS=<folder> python cut_set4.py OUTDIR"""
import sys
from cut_set2 import *
from cut_set2 import src
H=sosfilt(np.vstack([hp(100),peak(700,-1.5,1.0),peak(1800,-2.0,1.2),peak(3150,3.0,1.4)]),src("h")); n=401*2000; x=np.zeros(n)
lay(x,H,29.902,33.385,29.902,.008,.030)             # She only knew the county that she was in and the city that she was in.
lay(x,H,49.530,62.352,45.675,.010,.024)             # So I started sending her photos ... That's where I'm at.
finish("06_05vr",x,401,target=TARGET-.1,fade_out=.004,ratio=.7,lim=3.5)

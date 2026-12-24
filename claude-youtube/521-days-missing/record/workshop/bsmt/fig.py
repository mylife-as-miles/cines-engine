# where the figure, crate, pipe and patch fall in call / call_wide with the current file's points
from lay import *
C=cam_from(158,6,4.4,.95); scene(Cam(C,(-0.42,-0.2,.93),35),6,27,38,"call.png")
C=cam_from(163,6,5.5,.45); scene(Cam(C,(-0.55,-0.2,.80),27),6,27,38,"call_wide.png")
sheet(["call.png","call_wide.png"])

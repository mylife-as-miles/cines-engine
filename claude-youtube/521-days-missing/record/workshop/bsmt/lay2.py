from lay import *
t=6
C=cam_from(158,t,4.4,.95); scene(Cam(C,(-0.42,-0.2,.93),35),t,28,40,"call.png")
C=cam_from(163,t,5.5,.45); scene(Cam(C,(-0.55,-0.2,.80),27),t,28,40,"call_wide.png")
scene(Cam((0.4,1.0,.62),(-2.9,-1.25,.72),32),t,-50,36,"w1.png",False)
scene(Cam((0.2,1.5,.75),(-2.7,-1.45,.95),26),t,-50,33,"w2.png",False)
scene(Cam((1.2,-0.1,.6),(-2.9,-1.2,.62),35),t,-50,33,"w3.png",False)
scene(Cam((0.7,0.75,.45),(-2.9,-1.35,.62),35),t,-52,30,"w4.png",False)
sheet(["call.png","call_wide.png","w1.png","w2.png","w3.png","w4.png"])

import sys, json; sys.path.insert(0,"$WORK/ir")
from proj import show
TOP=0.86
def pts(sx=1.6, sy=1.41, H=2.55, B=(0.35,1.05), A=(-0.3,0.62), dawn=(0.15,-0.8), case=(0.45,-0.2), tote=(0.2,0.15), duf=(-0.56,0.12)):
    y0=sy-0.16
    d={"sc_lf_hi":(sx-0.56,y0,1.4),"sc_rf_hi":(sx+0.38,y0,1.4),"sc_rb_hi":(sx+0.38,sy+1.11,1.4),"sc_lb_hi":(sx-0.56,sy+1.11,1.4),"sc_rf_lo":(sx+0.38,y0,0),"sc_lf_lo":(sx-0.56,y0,0),
       "mouth_l":(sx-0.45,y0,0.9),"mouth_r":(sx+0.25,y0,0.9),"conv_end_l":(sx-0.4,0.2,0.6),"conv_end_r":(sx+0.22,0.2,0.6),"conv_end_r_floor":(sx+0.22,0.2,0),
       "monitor":(sx+0.5,y0-0.05,1.3),"traystack":(2.3,0.6,0.2),
       "door_panel":(-2.78,0.06,1.53),"door_top_far":(-2.8,0.76,2.13),"door_bot_near":(-2.8,-0.16,0),
       "dawn_head":(dawn[0],dawn[1],1.55),"dawn_feet":(dawn[0],dawn[1],0),"A_head":(A[0],A[1],1.65),"B_head":(B[0],B[1],1.6),"B_neck":(B[0],B[1],1.4),
       "case_top":(case[0],case[1],TOP+0.66),"tote":(tote[0],tote[1],TOP+0.2),"duf":(duf[0],duf[1],TOP+0.2),
       "bench_fl":(-1,-0.4,TOP),"bench_fr":(1,-0.4,TOP),"bench_bl":(-1,0.4,TOP),"bench_br":(1,0.4,TOP),
       "trof_c":(0,0,H)}
    return d
for c in json.loads(sys.argv[1]):
    kw=c.pop("pts",{}); show(c.pop("name","cam"), c, pts(**kw))

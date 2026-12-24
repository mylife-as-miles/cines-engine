import sys, json; sys.path.insert(0,"$WORK/ir")
from proj import show
TOP=0.86
def pts(dawn=(0.15,-0.8), A=(-0.3,0.62), case=(0.45,-0.25), tote=(0.2,0.15), duf=(-0.56,0.15), sx=1.4, sy=1.39, H=2.8, panel_y=0.06):
    d={"dawn_eye":(dawn[0],dawn[1],1.52),"dawn_bun_top":(dawn[0],dawn[1],1.63),"A_eye":(A[0],A[1],1.59),"A_cap":(A[0],A[1],1.78),
       "case_top_lnear":(case[0]+0.12,case[1]-0.18,TOP+0.66),"case_top_rfar":(case[0]-0.12,case[1]+0.18,TOP+0.66),"case_mid_l":(case[0]+0.12,case[1]-0.18,TOP+0.3),"case_mid_r":(case[0]-0.12,case[1]+0.18,TOP+0.3),
       "tote_top":(tote[0],tote[1],TOP+0.3),"tote_l":(tote[0],tote[1]-0.17,TOP+0.15),"tote_r":(tote[0],tote[1]+0.17,TOP+0.15),
       "duf_near":(duf[0]+0.37,duf[1],TOP+0.3),"duf_far":(duf[0]-0.37,duf[1],TOP+0.3),
       "panel_lo":(-2.78,panel_y,1.23),"panel_hi":(-2.78,panel_y,1.83),
       "trof_nl":(0.6,-0.3,H),"trof_nr":(0.6,0.3,H),"trof_fl":(-0.6,-0.3,H),"trof_fr":(-0.6,0.3,H),
       "bench_near_l":(1.0,-0.4,TOP),"bench_near_r":(1.0,0.4,TOP),
       "sc_front_l":(sx-0.56,sy-0.16,1.4),"sc_front_r":(sx+0.38,sy-0.16,1.4),"sc_front_l_lo":(sx-0.56,sy-0.16,0.0),"belt_end_l":(sx-0.39,sy-0.16-0.75,0.6),"belt_end_r":(sx+0.2,sy-0.16-0.75,0.6),
       "B_eye":(-0.1,1.32,1.5)}
    return d
for c in json.loads(sys.argv[1]):
    kw=c.pop("pts",{}); show(c.pop("name","cam"), c, pts(**kw))

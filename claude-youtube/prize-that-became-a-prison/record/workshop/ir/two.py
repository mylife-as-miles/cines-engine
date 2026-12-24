import sys; sys.path.insert(0,"$WORK/ir")
from proj import show
TOP=0.86
def pts(dawn=(0.15,-0.8), A=(-0.3,0.62), case=(0.45,0.02), tote=(0.0,-0.23), B=(-0.1,1.32), H=2.8):
    return {"dawn_head":(dawn[0],dawn[1],1.6),"dawn_feet":(dawn[0],dawn[1],0),"A_eye":(A[0],A[1],1.67),"A_cap":(A[0],A[1],1.87),
            "A_shL":(A[0]+0.2,A[1],1.45),"A_shR":(A[0]-0.2,A[1],1.45),
            "case_top_n":(case[0]+0.1,case[1],TOP+0.66),"case_top_f":(case[0]-0.1,case[1],TOP+0.66),"case_ymin":(case[0],case[1]-0.2,TOP+0.5),"case_ymax":(case[0],case[1]+0.2,TOP+0.5),
            "tote":(tote[0],tote[1],TOP+0.3),"panel_lo":(-2.78,0.06,1.23),"panel_hi":(-2.78,0.06,1.83),
            "trof_nl":(0.6,-0.3,H),"trof_nr":(0.6,0.3,H),"trof_fl":(-0.6,-0.3,H),"trof_fr":(-0.6,0.3,H),
            "bench_near_l":(1.0,-0.4,TOP),"bench_near_r":(1.0,0.4,TOP),"B_eye":(B[0],B[1],1.6)}
import json
for c in json.loads(sys.argv[1]):
    kw=c.pop("pts",{})
    show("two", c, pts(**kw))

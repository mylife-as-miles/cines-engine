import subprocess, sys, numpy as np
from PIL import Image
sys.path.insert(0, "$WORK/bsmt")
from grade import GRADE
S="$WORK/bsmt/"
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room/"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",R+"color_phone_dark.png","-vf",GRADE,S+"regrade.png"],check=True)
A=lambda p: np.asarray(Image.open(p).convert("RGB")).astype(int)
a,b=A(S+"regrade.png"),A(R+"color_phone_dark_graded.png")
print("the grade gives the approved picture back exactly:",(a==b).all(),abs(a-b).max())
d,o,s=[A(R+f"color_phone_{n}.png") for n in ("dark","on","signal")]
# along a line across the middle of the display, from the wool on the left to the wool on the right
y=610
for x in (400,600,700,760,800,830,850,860,866,868,870,872,874,876,880,900,960,1020,1040,1046,1050,1056,1070,1100,1160,1300):
    print(x,d[y,x],s[y,x],s[y,x]-d[y,x])

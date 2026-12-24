"""sheet.py tag n cols W : graded contact sheet of the states <tag>_sNN.png -> <tag>_sheet.png"""
import os, re, subprocess, sys
from PIL import Image
S=os.environ["S"]; RT=os.environ["ROOT"]; t,n,cols,W=sys.argv[1],[int(v) for v in sys.argv[2].split(",")],int(sys.argv[3]),int(sys.argv[4])
GR = eval(re.search(r"^GRADE = (\(.*?\))$", open(RT + "/scenes/shoot.py").read(), re.S | re.M).group(1))
H=W*9//16; rows=(len(n)+cols-1)//cols; im=Image.new("RGB",(W*cols,H*rows))
for i,k in enumerate(n):
    a=f"{S}/y/{t}_s{k:02d}.png"; b=f"{S}/y/_t.png"; subprocess.run(["ffmpeg","-loglevel","error","-y","-i",a,"-vf",GR,b],check=True)
    im.paste(Image.open(b).convert("RGB").resize((W,H),Image.LANCZOS),(W*(i%cols),H*(i//cols)))
os.remove(b); im.save(f"{S}/y/{t}_sheet.png"); print(im.size)

# contact sheet of the type stills, in the job order: 6 across, each 480x270 with its name under it (labels on the sheet only)
import json, sys
from PIL import Image, ImageDraw, ImageFont
SP='$WORK'
J=json.load(open(sys.argv[1])); out=sys.argv[2]; tw,th,lab,pad,cols=480,270,22,8,6
rows=(len(J)+cols-1)//cols
S=Image.new('RGB',(cols*(tw+pad)+pad,rows*(th+lab+pad)+pad),(22,23,27)); D=ImageDraw.Draw(S)
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
except Exception: F=ImageFont.load_default()
for i,j in enumerate(J):
    x=pad+(i%cols)*(tw+pad); y=pad+(i//cols)*(th+lab+pad)
    S.paste(Image.open(j['out']).convert('RGB').resize((tw,th),Image.LANCZOS),(x,y))
    D.text((x+2,y+th+3),j['out'].split('/')[-1][:-4],fill=(190,192,198),font=F)
S.save(out,quality=88); print(out,S.size)

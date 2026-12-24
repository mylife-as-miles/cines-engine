import json,sys
from PIL import Image,ImageDraw
d=json.load(open(sys.argv[1])); im=Image.new('RGB',(960,540),(20,20,20)); g=ImageDraw.Draw(im)
import colorsys
for i,(k,v) in enumerate(sorted(d.items(),key=lambda kv:-min(q[2] for q in kv[1]['p']))):
    c=tuple(int(255*x) for x in colorsys.hsv_to_rgb((i*.381)%1,.6,.95)); P=v['p']
    for a,b in v['e']:
        g.line((P[a][0],P[a][1],P[b][0],P[b][1]),fill=c)
im.save(sys.argv[2])

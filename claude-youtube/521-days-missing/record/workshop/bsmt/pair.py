"""pair.py out a.png b.png ...: pictures under each other, enlarged to 1280 wide"""
import sys; from PIL import Image
ims=[Image.open(p).convert("RGB") for p in sys.argv[2:]]; W=1280
ims=[i.resize((W,round(i.height*W/i.width)),Image.LANCZOS) for i in ims]
o=Image.new("RGB",(W,sum(i.height for i in ims)+6*(len(ims)-1)),(90,0,90)); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+6
o.save(sys.argv[1])

import sys
from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
h=w*9//16; rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*h))
for i,im in enumerate(ims): S.paste(im.resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
S.save(out)

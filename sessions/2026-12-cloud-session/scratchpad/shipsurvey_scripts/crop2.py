import sys, os
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(os.path.join(src,'66e9efc3-image.jpg')).convert('RGB')
c = im.crop((0,640,862,1000)); c = c.resize((c.width*2, c.height*2), Image.LANCZOS); c.save(os.path.join(out,'z_66e9efc3_panel2.png'))
c = im.crop((0,180,862,615)); c.save(os.path.join(out,'z_66e9efc3_panel1.png'))
print(im.size)

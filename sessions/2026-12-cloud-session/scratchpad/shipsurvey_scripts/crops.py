import sys, os
from PIL import Image
src = sys.argv[1]; out = sys.argv[2]
jobs = [
 ('14c23af1-image.jpg', (60,200,260,300), 'z_14c23af1_left.png'),
 ('14c23af1-image.jpg', (820,220,1024,310), 'z_14c23af1_right.png'),
 ('2c6d58e0-image.jpg', (340,180,700,300), 'z_2c6d58e0_centre.png'),
 ('2c6d58e0-image.jpg', (0,170,140,300), 'z_2c6d58e0_left.png'),
 ('2c6d58e0-image.jpg', (930,150,1024,300), 'z_2c6d58e0_right.png'),
 ('b1d66300-image.jpg', (420,160,530,230), 'z_b1d66300_ship.png'),
 ('5665b79a-image.png', (860,240,1000,350), 'z_5665b79a_boat.png'),
]
for f, box, name in jobs:
    im = Image.open(os.path.join(src,f)).convert('RGB').crop(box)
    s = max(1, 800//im.width)
    im = im.resize((im.width*s, im.height*s), Image.LANCZOS)
    im.save(os.path.join(out,name))
print('ok')

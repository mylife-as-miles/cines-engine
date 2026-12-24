import sys
from PIL import Image
tag=sys.argv[1]; poses=sys.argv[2].split(','); views=sys.argv[3].split(',')
sz=Image.open(f'{tag}_{poses[0]}_{views[0]}.png').size
W=Image.new('RGB',(sz[0]*len(views),sz[1]*len(poses)))
for r,p in enumerate(poses):
    for c,v in enumerate(views):
        W.paste(Image.open(f'{tag}_{p}_{v}.png').convert('RGB'),(c*sz[0],r*sz[1]))
W.save(f'{tag}_sheet.png')

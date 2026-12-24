import json, numpy as np
from PIL import Image
F='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
cam=__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'page'
r=np.asarray(Image.open(F+f'raw/evidence_table/{cam}.png').convert('RGB')).astype(float)
g=np.asarray(Image.open(F+f'graded/evidence_table/{cam}.jpg').convert('RGB')).astype(float)
L=lambda a: a@[0.2126,0.7152,0.0722]
lr,lg=L(r),L(g)
pages=json.load(open(F+f'raw/evidence_table/{cam}.corners.json'))['pages']
def H(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A.append([x,y,1,0,0,0,-u*x,-u*y,-u]); A.append([0,0,0,x,y,1,-v*x,-v*y,-v])
    _,_,Vt=np.linalg.svd(np.array(A)); return Vt[-1].reshape(3,3)
for pg in pages:
    c=pg['corners']
    # sheet mm coords: x 0..210 left->right, y 0..297 head->foot
    src=[(0,0),(210,0),(210,297),(0,297)]
    dst=[c['top_left'],c['top_right'],c['bottom_right'],c['bottom_left']]
    h=H(src,dst)
    def px(x,y):
        p=h@[x,y,1]; return p[0]/p[2],p[1]/p[2]
    def s(img,x,y,rad=1):
        X,Y=px(x,y); X,Y=int(round(X)),int(round(Y)); return img[Y-rad:Y+rad+1,X-rad:X+rad+1].mean()
    print('==',pg['sheet'])
    ds=[-3,-1.5,-0.5,0.5,1,2,3,4,6,8,10,12,15,20,30]
    print('dist mm (neg=on wood)',ds)
    for edge,fn in (('left x=0',lambda d,t:(d,t)),('right x=210',lambda d,t:(210-d,t)),('head y=0',lambda d,t:(t,d)),('foot y=297',lambda d,t:(t,297-d))):
        for t in ((75,150,225) if 'x=' in edge else (50,105,160)):
            print(edge,'at',t,'raw',[int(s(lr,*fn(d,t))) for d in ds])
    # px per mm
    a=np.array(px(100,148)); b=np.array(px(110,148)); print('px/mm x at centre',np.linalg.norm(b-a)/10)

import sys
from PIL import Image, ImageDraw, ImageFont
D='$WORK/thumbrev/'
T='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/thumbs/'
titles={'a':'She Said the Bags Were Hers. It Cost Her 12 Years','b':'She Keeps Asking Her Brother the Same Question','c':'The Prize That Became a Prison'}
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',13)
fs=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf',11)
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.size[0]-1,im.size[1]-1],r,fill=255)
    out=Image.new('RGBA',im.size); out.paste(im,(0,0),m); return out
for size in (160,120):
  h=round(size*9/16)
  for mode,bg,fg,sub in (('light',(255,255,255),(15,15,15),(96,96,96)),('dark',(15,15,15),(241,241,241),(170,170,170))):
    W=size+300; H=(h+14)*3+14
    can=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(can)
    y=14
    for k in 'abc':
        im=Image.open(T+f'thumb_{k}.jpg').convert('RGB').resize((size,h),Image.LANCZOS)
        im=rounded(im,6 if size==160 else 5)
        can.paste(im,(10,y),im)
        d.text((size+20,y),titles[k],font=f,fill=fg)
        d.text((size+20,y+20),'Channel · 12K views · 2 days ago',font=fs,fill=sub)
        y+=h+14
    can.save(D+f'feed_{mode}_{size}.png')
    can.resize((W*2,H*2),Image.NEAREST).save(D+f'feed_{mode}_{size}_x2.png')

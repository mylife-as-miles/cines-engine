from PIL import Image
import statistics as st
T='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/thumbs/'
def lin(c):
    c=c/255; return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def L(p): r,g,b=p; return 0.2126*lin(r)+0.7152*lin(g)+0.0722*lin(b)
for k in 'abc':
    im=Image.open(T+f'thumb_{k}.jpg').convert('RGB')
    g=im.convert('L'); px=list(g.getdata())
    mean=sum(px)/len(px)
    dark=sum(1 for v in px if v<30)/len(px)
    w,h=g.size
    border=[g.getpixel((x,y)) for x in range(0,w,4) for y in (0,1,2,h-3,h-2,h-1)]+[g.getpixel((x,y)) for y in range(0,h,4) for x in (0,1,2,w-3,w-2,w-1)]
    # outer 10% ring mean
    ring=[g.getpixel((x,y)) for x in range(0,w,8) for y in range(0,h,8) if x<w*0.08 or x>w*0.92 or y<h*0.1 or y>h*0.9]
    print(k,'mean luma %.1f'%mean,'pct<30: %.0f%%'%(dark*100),'edge px mean %.1f'%(sum(border)/len(border)),'outer-ring mean %.1f'%(sum(ring)/len(ring)))
    # Contrast vs dark feed 0f0f0f
    Lf=L((15,15,15)); Le=L((int(sum(border)/len(border)),)*3)
    print('   edge contrast vs #0f0f0f: %.2f:1'%((max(Lf,Le)+0.05)/(min(Lf,Le)+0.05)))

import numpy as np, colorsys
from PIL import Image
D='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/leather_market/'
def s(n,x0,y0,x1,y1,lab):
    a=np.asarray(Image.open(D+n).convert('RGB')).astype(float)[y0:y1,x0:x1].reshape(-1,3)
    m=np.median(a,0); h,sa,v=colorsys.rgb_to_hsv(*(m/255))
    print(f'{n:10s} {lab:28s} rgb {m.astype(int)} hue {h*360:5.0f} sat {sa:.2f} val {v*255:.0f}')
for args in [('stall.jpg',295,330,340,390,'yellow tote left'),('stall.jpg',630,260,680,300,'pink tote centre'),
             ('stall.jpg',235,350,280,400,'green bag left'),('stall.jpg',330,230,365,290,'blue bag left'),
             ('stall.jpg',840,250,880,300,'grey-green right'),('stall.jpg',620,480,720,550,'counter white tote'),
             ('stall.jpg',520,190,580,230,'grey tote top'),('stall.jpg',560,280,600,320,'burgundy'),
             ('stall.jpg',800,180,850,220,'blue right'),('stall.jpg',230,120,280,160,'top left'),
             ('wide.jpg',730,270,760,295,'pink tote'),('wide.jpg',775,268,800,290,'white tote'),
             ('wide.jpg',812,262,832,285,'blue tote'),('wide.jpg',765,225,795,245,'green/teal top'),
             ('wide.jpg',758,330,785,348,'blue shoulder'),('wide.jpg',650,282,670,310,'white hobo')]:
    s(*args)

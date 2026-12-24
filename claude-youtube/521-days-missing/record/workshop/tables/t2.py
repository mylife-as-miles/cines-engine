import sys; sys.path.insert(0,'$WORK/tables')
from col import *
from PIL import Image, ImageDraw
P={ 'yellow':(.80,.66,.035),'violet':(.20,.045,.42),'white':(.80,.76,.68),'green':(.045,.33,.05),'red':(.55,.012,.022),
 'turq':(.03,.42,.46),'cobalt':(.015,.075,.60),'sea':(.04,.38,.20),'pink':(.68,.11,.24),'sky':(.22,.45,.80),
 'waln_l':(.20,.095,.042),'waln_d':(.05,.020,.009),'mahog':(.17,.042,.020),'honey':(.42,.20,.065),'burg':(.16,.012,.025),'greenlea':(.02,.11,.045),'cream':(.78,.68,.50),'brass':(.80,.56,.22),
 'blotter':(.02,.14,.055),'mapgreen':(.17,.32,.10),'ochre':(.62,.42,.14),'tan':(.66,.52,.32),'lake':(.10,.34,.72),'paperC':(.82,.76,.62)}
L={'lamp':(1,.80,.54),'gold':(1,.74,.44),'sun':(1,.74,.46),'blue':(.30,.50,1.0),'sky':(.45,.66,1.0)}
rows=[(l,e) for l in L for e in ((.15,.5,1.2) if l!='blue' and l!='sky' else (.06,.2,.6))]
im=Image.new('RGB',(130+len(rows)*80,40*len(P)+20)); d=ImageDraw.Draw(im)
for j,(l,e) in enumerate(rows): d.text((132+j*80,4),f'{l} {e}',fill='white')
for i,(k,a) in enumerate(P.items()):
    d.text((4,30+i*40),k,fill='white')
    for j,(l,e) in enumerate(rows):
        c=look(np.array(a)*np.array(L[l])*e); d.rectangle((130+j*80,20+i*40,208+j*80,58+i*40),fill=tuple(int(v) for v in c)); d.text((134+j*80,24+i*40),str(int(luma(c))),fill='white')
im.save('pal.png')

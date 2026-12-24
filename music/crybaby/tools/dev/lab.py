import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
FILES=['a8d070b1','2eaf8ff1','fdd12d5b','42b7d469']
FIRST={'a8d070b1':[1,5,10,14,18],'2eaf8ff1':[21,25,29,33,36],'fdd12d5b':[38,41,43,46,50],'42b7d469':[55,58,61,65,70]}
STEP='CDEFGAB'
def nm(base,k): n=base+k; return STEP[n%7]+str(n//7)
TRE=4*7+2; BAS=2*7+4
def staves(a):
    c=(a[:,60:1020]<215).sum(1); rows=np.where(c>700)[0]; rows=rows[(rows>450)&(rows<1880)]
    lines=[]
    for r in rows:
        if lines and r-lines[-1][-1]<=1: lines[-1].append(r)
        else: lines.append([r])
    ys=[float(np.mean(l)) for l in lines]; st=[]; i=0
    while i+4<len(ys):
        d=np.diff(ys[i:i+5])
        if d.max()-d.min()<2.5 and 6<d.mean()<30: st.append(ys[i:i+5]); i+=5
        else: i+=1
    return st
font=ImageFont.load_default()
SC=3.2
os.makedirs('lab',exist_ok=True)
for f in FILES:
    a=np.array(Image.open(U+f+'-image.png').convert('L')); im=Image.fromarray(a).convert('RGB')
    st=staves(a); sys_=[(st[i],st[i+1]) for i in range(0,len(st)-1,2)]
    print(f,len(st),[round(s[0]) for s in st])
    for (rh,lh),b in zip(sys_,FIRST[f]):
        sp=(rh[4]-rh[0])/4; y0=int(rh[0]-7*sp); y1=int(lh[4]+7*sp)
        for h,(x0,x1) in enumerate([(25,560),(520,1075)]):
            c=im.crop((x0,y0,x1,y1)); c=c.resize((int(c.width*SC),int(c.height*SC)),Image.LANCZOS)
            W=150; out=Image.new('RGB',(c.width+W,c.height),'white'); out.paste(c,(W,0)); d=ImageDraw.Draw(out)
            for stf,lab in ((rh,'R'),(lh,'L')):
                bot=stf[4]
                for k in range(-8,17):
                    y=(bot-k*sp/2-y0)*SC
                    if y<0 or y>c.height: continue
                    col=(0,90,255) if k%2==0 else (230,60,0)
                    d.text((2,y-5),f'{lab} b:{nm(BAS,k):3s} t:{nm(TRE,k)}',fill=col,font=font)
                    for x in range(W,out.width,14): d.point((x,y),fill=(150,190,255) if k%2==0 else (255,190,150))
            out.save(f'lab/m{b:02d}_{h}.png')

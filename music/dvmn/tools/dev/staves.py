import numpy as np, sys
from PIL import Image
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
f=sys.argv[1]
im=np.asarray(Image.open(U+f+'-image.png').convert('L')).astype(float)
dark=(im<215)
H,W=dark.shape
rowfrac=dark[:, int(W*0.2):int(W*0.92)].mean(1)
lines=[y for y in range(H) if rowfrac[y]>0.33]
# group adjacent rows
grp=[]
for y in lines:
    if grp and y-grp[-1][-1]<=1: grp[-1].append(y)
    else: grp.append([y])
c=[np.mean(g) for g in grp]
# group into staves of 5 with spacing
st=[];i=0
while i < len(c)-4:
    d=np.diff(c[i:i+5])
    if d.max()-d.min()<1.5 and 2<d.mean()<12:
        st.append((round(c[i],1),round(d.mean(),2))); i+=5
    else: i+=1
print(f, im.shape, 'staves:',len(st)); print(st)

timeout 500 ./go.sh parent 420 --crop 0.34 0.56 0.08 0.42 >/dev/null 2>&1
../gfxenv/bin/python - <<'E'
import numpy as np
from PIL import Image
i=np.load('rc_parent_id.npy'); n=open('rc_parent_names.txt').read().splitlines(); k=[a for a,b in enumerate(n) if b=='parent_Fitted_body'][0]
a=np.asarray(Image.open('rc_parent.png').convert('RGB')).astype(int); m=i==k
print('hand mean',a[m].mean(0).round(),'median',np.median(a[m],axis=0),'max',a[m].max(0))
im=Image.open('rc_parent.png').crop((170,80,360,280)); im.resize((760,800),0).save('hand.png')
E

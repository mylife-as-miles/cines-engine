import sys, numpy as np
from PIL import Image
a=np.load(sys.argv[1]); k=float(sys.argv[3]) if len(sys.argv)>3 else 4.0
b=np.clip(a*k,0,None); b=b/(1+b*.6); b=np.clip(b,0,1)**(1/2.2)
Image.fromarray((b*255).astype(np.uint8)).resize((960,540),Image.LANCZOS).save(sys.argv[2])

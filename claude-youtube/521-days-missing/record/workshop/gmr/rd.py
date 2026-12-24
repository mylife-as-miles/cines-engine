from PIL import Image
import os
S="$WORK"
for k in range(6):
    p=S+f"/gmr/swg_{k}.png"
    if not os.path.exists(p): continue
    g=Image.open(p).convert("RGB"); print(k)
    for i in range(5): print("  ",[g.getpixel((j*64+32,i*64+32)) for j in range(10)])

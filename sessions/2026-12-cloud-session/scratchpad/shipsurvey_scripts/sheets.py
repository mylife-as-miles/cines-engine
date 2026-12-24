import sys, os
from PIL import Image, ImageDraw, ImageFont
src = sys.argv[1]; out = sys.argv[2]
files = sorted(f for f in os.listdir(src) if f.lower().endswith(('.jpg','.jpeg','.png','.webp')))
print(len(files))
W=400; H=300; cols=4; per=12
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    font = ImageFont.load_default()
for s in range(0, len(files), per):
    chunk = files[s:s+per]
    rows = (len(chunk)+cols-1)//cols
    sheet = Image.new('RGB', (cols*W, rows*(H+24)), (40,40,40))
    d = ImageDraw.Draw(sheet)
    for i,f in enumerate(chunk):
        try:
            im = Image.open(os.path.join(src,f)); sz = im.size; im = im.convert('RGB')
            im.thumbnail((W-4,H-4))
        except Exception as e:
            im = None; sz = ('err',)
        x = (i%cols)*W; y = (i//cols)*(H+24)
        if im: sheet.paste(im, (x+(W-im.width)//2, y+(H-im.height)//2))
        d.rectangle([x, y+H, x+W, y+H+24], fill=(0,0,0))
        d.text((x+4, y+H+3), f"{s+i+1:02d} {f} {sz[0]}x{sz[1] if len(sz)>1 else ''}", fill=(255,255,0), font=font)
    sheet.save(os.path.join(out, f"sheet_{s//per+1:02d}.jpg"), quality=85)

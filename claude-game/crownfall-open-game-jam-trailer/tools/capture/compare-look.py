"""Side-by-side panels with labels: python3 tools/capture/compare-look.py out.jpg --cols 3 --width 640 \
     "label|path" "label|path" ...   (an empty path leaves a black panel; rows fill left to right)"""
import sys
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
out = args.pop(0)
cols, width = 3, 640
if '--cols' in args: i = args.index('--cols'); cols = int(args[i + 1]); del args[i:i + 2]
if '--width' in args: i = args.index('--width'); width = int(args[i + 1]); del args[i:i + 2]
height = width * 9 // 16
rows = (len(args) + cols - 1) // cols
sheet = Image.new('RGB', (cols * width, rows * height), (0, 0, 0))
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(12, width // 40))
except OSError: font = ImageFont.load_default()
for n, spec in enumerate(args):
    label, _, path = spec.partition('|')
    x, y = (n % cols) * width, (n // cols) * height
    if path:
        im = Image.open(path).convert('RGB')
        scale = max(width / im.width, height / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        left, top = (im.width - width) // 2, (im.height - height) // 2
        sheet.paste(im.crop((left, top, left + width, top + height)), (x, y))
    draw = ImageDraw.Draw(sheet)
    box = draw.textbbox((x + 8, y + 6), label, font=font)
    draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=(0, 0, 0))
    draw.text((x + 8, y + 6), label, fill=(255, 255, 255), font=font)
sheet.save(out, quality=88)
print(out, sheet.size)

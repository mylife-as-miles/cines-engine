# usage: python3 -I tools/thumbs/cutout.py <birefnet_lite model.onnx> <photo.jpg> <out.png>   (model: onnx-community/BiRefNet_lite-ONNX, MIT)
# Cut a person out of a photo with BiRefNet lite (MIT), locally on the CPU. Writes an RGBA PNG and the matte.
import sys, numpy as np, onnxruntime as ort
from PIL import Image
model, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert('RGB'); W, H = im.size
x = np.asarray(im.resize((1024, 1024), Image.BILINEAR), dtype=np.float32) / 255.0
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
x = x.transpose(2, 0, 1)[None].astype(np.float32)
s = ort.InferenceSession(model, providers=['CPUExecutionProvider'])
y = s.run(None, {s.get_inputs()[0].name: x})[-1]
m = 1 / (1 + np.exp(-y[0, 0])) if y.min() < 0 or y.max() > 1 else y[0, 0]
mat = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
mat.save(out.replace('.png', '_matte.png'))
rgba = im.copy(); rgba.putalpha(mat); rgba.save(out)
print(src, W, H, 'done')

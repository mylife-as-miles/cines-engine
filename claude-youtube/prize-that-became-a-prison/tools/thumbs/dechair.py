# usage: python3 -I tools/thumbs/dechair.py <01 cut-out.png> <out.png>
# 01's matte kept the rattan chair behind her right shoulder: drop the light pixels in that box, keep her hair and coat.
import sys, numpy as np
from PIL import Image, ImageFilter
src = Image.open(sys.argv[1]).convert('RGBA'); a = np.asarray(src).astype(np.float32); H, W = a.shape[:2]
lum = 0.2126*a[...,0] + 0.7152*a[...,1] + 0.0722*a[...,2]
yy, xx = np.mgrid[0:H, 0:W] / [H, W][0], np.mgrid[0:H, 0:W][1] / W
yy = np.mgrid[0:H, 0:W][0] / H
box = (xx > 0.465) & (xx < 0.74) & (yy > 0.44) & (yy < 0.72)
chair = box & (lum > 62)
m = Image.fromarray((chair*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
k = np.asarray(m).astype(np.float32)/255
a[...,3] = a[...,3] * (1 - k)
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(sys.argv[2])
# then open the alpha inside the box (min then max, 9 px): the chair's thin dark rim goes, her coat and hair stay
al = Image.fromarray(a[...,3].clip(0,255).astype(np.uint8))
op = np.asarray(al.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))).astype(np.float32)
bx = Image.fromarray((box*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)); bk = np.asarray(bx).astype(np.float32)/255
a[...,3] = a[...,3]*(1-bk) + np.minimum(a[...,3], op)*bk
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(sys.argv[2])
# and a dark spike left of her neck (the chair's rim, x .46-.53, y .44-.53): a wider opening there, 15 px
b2 = (xx > 0.455) & (xx < 0.535) & (yy > 0.435) & (yy < 0.535)
al = Image.fromarray(a[...,3].clip(0,255).astype(np.uint8))
op = np.asarray(al.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15))).astype(np.float32)
bk = np.asarray(Image.fromarray((b2*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255
a[...,3] = a[...,3]*(1-bk) + np.minimum(a[...,3], op)*bk
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(sys.argv[2])

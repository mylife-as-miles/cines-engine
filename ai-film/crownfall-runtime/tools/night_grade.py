"""Free night grade for a still that came back looking like dusk.

Usage: python3 tools/night_grade.py src.png dst.png dark [keepred]
  dark: how dark the base goes (0.68 was used for R12 and R14 on 12 December).

What it does: finds the fire (warm, bright pixels), blurs that mask a little
and keeps those pixels as they were; everything else is desaturated, given a
gamma of 1.35, darkened by `dark` and cooled toward the bible's muted sky
(#829498). Solforiz's green is kept saturated through its own mask; with
`keepred`, Aethelgard's blood red is kept too (used for the character stills).
Costs nothing; used before paying a model to draw the still again.
"""
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst, dark = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)/255
r,g,b = a[...,0],a[...,1],a[...,2]
lum = 0.2126*r+0.7152*g+0.0722*b
# fire: warm and bright
warm = np.clip((r-b-0.18)*3,0,1) * np.clip((lum-0.35)*2.5,0,1)
m = Image.fromarray((warm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
m = np.asarray(m).astype(np.float32)/255
m = np.clip(m*1.6,0,1)[...,None]
# night base: darker, gamma down, desaturate, cool (toward #829498 in shadows)
l3 = lum[...,None]
gm = np.clip((g-np.maximum(r,b)-0.02)*8,0,1)[...,None]
# keep Aethelgard's blood red as well: red well above green and blue, and not bright (cloth, not fire)
if len(sys.argv) > 4 and sys.argv[4] == 'keepred':
    gm = np.maximum(gm, (np.clip((r-np.maximum(g,b)-0.10)*6,0,1)*np.clip((0.75-lum)*4,0,1))[...,None])
gm = np.asarray(Image.fromarray((gm[...,0]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[...,None]/255
desat = a*(0.55+0.45*gm) + l3*0.45*(1-gm)
base = np.power(desat, 1.35) * dark * (1+0.5*gm)
cool = np.array([0.80,0.94,1.10],dtype=np.float32)
base = np.clip(base*cool,0,1)
out = base*(1-m) + a*m
Image.fromarray((np.clip(out,0,1)*255+0.5).astype(np.uint8)).save(dst)

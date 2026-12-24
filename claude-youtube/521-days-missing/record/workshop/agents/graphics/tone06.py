"""tone06.py ID OUT.png CROP(x0,y0,x1,y1) FULL.png [CROPPED.png]: the edit's own tone on a picture (the crop laid into the full frame first)"""
import sys, json; sys.path.insert(0, "tools")
import cv2, numpy as np, tone
i, o, c, full = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], cv2.imread(sys.argv[4])
if len(sys.argv) > 5: full[c[1]:c[3], c[0]:c[2]] = cv2.imread(sys.argv[5])
t = json.load(open("design/edit/tones.json"))[i]; r = tone.apply(full[..., ::-1].copy(), t); cv2.imwrite(o, r[c[1]:c[3], c[0]:c[2], ::-1])

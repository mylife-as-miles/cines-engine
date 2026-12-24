"""ba.py ID OLD.mp4 NEW.mp4 OUT.jpg x0,y0,x1,y1 CELLW f,f,..  [raw]: old frames in the upper row, new ones below, under the film's tone"""
import sys, json; sys.path[:0] = ["tools", "$WORK/agents/graphics"]
import cv2, numpy as np, fr, tone
i, a, b, out, box, cw, fs = sys.argv[1:8]; x0, y0, x1, y1 = map(int, box.split(",")); cw = int(cw); T = json.load(open("design/edit/tones.json"))[i]; R = []
for v in (a, b):
    r = []
    for f in map(int, fs.split(",")):
        im = fr.frames(v, f)[0] if False else fr.frames(v, f, f + 1)[0]
        im = im if "raw" in sys.argv else tone.apply(im.copy(), T); im = im[y0:y1, x0:x1]; r.append(cv2.resize(im, (cw, round(cw * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA if cw < x1 - x0 else cv2.INTER_CUBIC))
    R.append(np.hstack(r))
cv2.imwrite(out, np.vstack(R)[..., ::-1], [1, 92])

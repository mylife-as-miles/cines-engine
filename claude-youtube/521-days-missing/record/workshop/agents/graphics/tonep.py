"""tonep.py ID OUTPREFIX IMG IMG ... : the edit's tone of shot ID on pictures of any size"""
import sys, json; sys.path.insert(0, "tools")
import cv2, tone, os
t = json.load(open("design/edit/tones.json"))[sys.argv[1]] if not sys.argv[1].startswith("{") else json.loads(sys.argv[1])
for p in sys.argv[3:]: cv2.imwrite(sys.argv[2] + os.path.basename(p), tone.apply(cv2.imread(p)[..., ::-1].copy(), t)[..., ::-1])

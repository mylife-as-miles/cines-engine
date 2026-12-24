"""sheets.py THUMBS.npz   sheet.jpg: first and last picture of the shots with a tone of mine, out of the finished film (curve in it); overview.jpg: the middle picture of every shot"""
import sys, json, numpy as np, cv2
L = "$WORK/agents/look/"; Z = np.load(sys.argv[1]); NO = {"v2-02-11b", "v2-02-11d", "v2-03-02"}
MINE = [i for i in dict.fromkeys(x.split(":")[0] for x in open(L + "items.txt").read().split()) if i in Z.files and i not in NO]
def put(im, t, w):
    a = cv2.resize(im[..., ::-1], (w, w * 9 // 16), interpolation=cv2.INTER_AREA); s = w / 900
    cv2.putText(a, t, (6, a.shape[0] - 7), 0, s, (0, 0, 0), 3, 16); cv2.putText(a, t, (6, a.shape[0] - 7), 0, s, (235, 235, 235), 1, 16); return a
def grid(T, c, p, q=90):
    T = T + [np.zeros_like(T[0])] * (-len(T) % c); cv2.imwrite(p, np.vstack([np.hstack(T[k:k + c]) for k in range(0, len(T), c)]), [1, q])
grid([put(Z[i][k], i[3:] + (" first" if k == 0 else " last"), 400) for i in MINE for k in (0, 2)], 6, L + "sheet.jpg")
al = [i for i in Z.files if i not in NO]; h = len(al) // 2 + 1
for n, part in enumerate((al[:h], al[h:])): grid([put(Z[i][1], i[3:], 320) for i in part], 6, L + f"t/over{n}.jpg")
print(len(MINE), "shots in the sheet:", " ".join(i[3:] for i in MINE))

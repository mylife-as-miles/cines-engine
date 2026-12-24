"""Contact sheets from the thumbs: python3 -I sheet.py out.jpg start end step [cols] [w]"""
import sys, cv2, numpy as np, csv
sys.path.insert(0, '/dev/shm/mw/lib')
import frames

def label(im, txt, scale=0.5):
    cv2.putText(im, txt, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, txt, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 1, cv2.LINE_AA)

def make(out, idxs, cols=4, w=480):
    L = frames.log()
    h = w * 9 // 16
    rows = (len(idxs) + cols - 1) // cols
    S = np.zeros((rows * (h + 2), cols * (w + 2), 3), np.uint8)
    for k, i in enumerate(idxs):
        t = cv2.imread('/dev/shm/mw/smear/thumbs/t_%04d.jpg' % i)
        if t is None: continue
        if t.shape[1] != w: t = cv2.resize(t, (w, h), interpolation=cv2.INTER_AREA)
        label(t, '%d %s' % (i, L[i]['moment'][:28]), 0.42 if w < 400 else 0.5)
        r, c = divmod(k, cols)
        S[r * (h + 2):r * (h + 2) + h, c * (w + 2):c * (w + 2) + w] = t
    cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 85])

if __name__ == '__main__':
    out, a, b, st = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    w = int(sys.argv[6]) if len(sys.argv) > 6 else 480
    make(out, list(range(a, b + 1, st)), cols, w)

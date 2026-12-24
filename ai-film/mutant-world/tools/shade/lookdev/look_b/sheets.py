import sys, cv2, numpy as np
D = '/dev/shm/mw/look_b'
def lab(im, s, scale=1.0):
    cv2.putText(im, s, (10, int(34*scale)), cv2.FONT_HERSHEY_SIMPLEX, 1.0*scale, (0, 0, 0), int(5*scale)+1)
    cv2.putText(im, s, (10, int(34*scale)), cv2.FONT_HERSHEY_SIMPLEX, 1.0*scale, (0, 255, 255), max(1,int(2*scale)))
    return im
def after(f): return cv2.imread(f'{D}/out/a_{f:04d}.jpg')
def before(f): return cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png')
def grid(fs, w, cols, out, src=after, q=88):
    h = w * 9 // 16; tiles = []
    for f in fs:
        tiles.append(lab(cv2.resize(src(f), (w, h), interpolation=cv2.INTER_AREA), str(f), w/640))
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, q])
def pairs(fs, w, out):
    h = w * 9 // 16; rows = []
    for f in fs:
        a = lab(cv2.resize(before(f), (w, h), interpolation=cv2.INTER_AREA), f'{f} before', w/640)
        b = lab(cv2.resize(after(f), (w, h), interpolation=cv2.INTER_AREA), f'{f} after', w/640)
        rows.append(np.hstack([a, np.full((h, 6, 3), 255, np.uint8), b]))
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
def full(f, out):  # full-size before over after
    a = lab(before(f).copy(), f'{f} before'); b = lab(after(f).copy(), f'{f} after')
    cv2.imwrite(out, np.vstack([a, np.full((8, 1920, 3), 255, np.uint8), b]), [cv2.IMWRITE_JPEG_QUALITY, 88])
def crops(spec, out, cw=560, ch=420):
    rows = []
    for f, x, y in spec:
        a = before(f)[y:y+ch, x:x+cw].copy(); b = after(f)[y:y+ch, x:x+cw].copy()
        lab(a, f'{f} before', 0.7); lab(b, f'{f} after', 0.7)
        rows.append(np.hstack([a, np.full((ch, 6, 3), 255, np.uint8), b]))
    # two pairs per row
    if len(rows) % 2: rows.append(np.zeros_like(rows[0]))
    rr = [np.hstack([rows[i], np.full((ch, 14, 3), 255, np.uint8), rows[i+1]]) for i in range(0, len(rows), 2)]
    cv2.imwrite(out, np.vstack(rr), [cv2.IMWRITE_JPEG_QUALITY, 90])
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'draft':
        grid([2560, 2716, 613, 1850, 2200, 3146], 640, 3, f'{D}/{sys.argv[2]}')

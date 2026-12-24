import cv2, numpy as np, sys, os, re, glob
# usage: sheet.py <thumbdir> <outprefix> <cols> <rows> <tilew> [frame numbers comma-separated] 
d, out, cols, rows, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
files = {}
for f in glob.glob(os.path.join(d, '*.webp')):
    m = re.search(r'_frame_(\d+)(?:_thumb)?\.webp$', f)
    if m: files[int(m.group(1))] = f
nums = sorted(files)
if len(sys.argv) > 6:
    nums = [int(x) for x in sys.argv[6].split(',')]
th = int(tw * 9 / 16)
per = cols * rows
for p in range(0, len(nums), per):
    chunk = nums[p:p+per]
    r = (len(chunk) + cols - 1) // cols
    sheet = np.full((r * (th + 4), cols * (tw + 4), 3), 30, np.uint8)
    for i, n in enumerate(chunk):
        im = cv2.imread(files[n])
        h, w = im.shape[:2]
        s = min(tw / w, th / h)
        im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        y0 = (i // cols) * (th + 4) + (th - im.shape[0]) // 2
        x0 = (i % cols) * (tw + 4) + (tw - im.shape[1]) // 2
        sheet[y0:y0+im.shape[0], x0:x0+im.shape[1]] = im
        lx, ly = (i % cols) * (tw + 4) + 4, (i // cols) * (th + 4) + 4
        fs = tw / 320
        cv2.rectangle(sheet, (lx, ly), (lx + int(60*fs), ly + int(26*fs)), (0, 0, 0), -1)
        cv2.putText(sheet, str(n), (lx + 3, ly + int(20*fs)), cv2.FONT_HERSHEY_SIMPLEX, 0.7*fs, (0, 255, 255), max(1,int(2*fs)))
    fn = f"{out}_{p//per+1:02d}.jpg" if len(nums) > per else f"{out}.jpg"
    cv2.imwrite(fn, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(fn, chunk[0], chunk[-1])

#!/usr/bin/env python3
"""A composition board: frames from the cut with the composition drawn over them, and what each one says.

    /home/user/ocio/.venv/bin/python tools/comp_board.py edits/composition_board.json design/edit/composition_board.jpg

Spec: {"video": "...", "cols": 2, "frames": [{"t": 13.6, "title": "...", "note": "...", "marks": [...]}, ...]}
Marks are in fractions of the frame (0..1):
  {"thirds": true} | {"axis": x} | {"line": [x0, y0, x1, y1]} | {"vp": [x, y], "from": [[x, y], ...]} |
  {"rect": [x0, y0, x1, y1], "label": "..."} | {"shade": [x0, y0, x1, y1], "label": "..."} |
  {"tri": [[x, y], [x, y], [x, y]]} | {"dot": [x, y], "r": 0.05, "label": "..."}
"""
import json, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, ACC = (245, 245, 245), (80, 200, 255)          # white lines, amber accents (BGR)


def frame(video, t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-f', 'rawvideo',
                        '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True)
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', video], capture_output=True, text=True)
    w, h = (int(x) for x in p.stdout.strip().split(','))
    return np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3).copy()


def label(img, text, x, y, color=ACC, scale=0.42):
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, 1)
    cv2.rectangle(img, (x - 3, y - th - 4), (x + tw + 3, y + 4), (20, 20, 20), -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)


def draw(img, marks):
    h, w = img.shape[:2]
    P = lambda x, y: (int(round(x * w)), int(round(y * h)))
    over = img.copy()
    for m in marks:
        if m.get('shade'):
            x0, y0, x1, y1 = m['shade']
            cv2.rectangle(over, P(x0, y0), P(x1, y1), (40, 40, 40), -1)
    img[:] = cv2.addWeighted(over, 0.35, img, 0.65, 0)
    for m in marks:
        if m.get('thirds'):
            for k in (1, 2):
                cv2.line(img, P(k / 3, 0), P(k / 3, 1), INK, 1, cv2.LINE_AA)
                cv2.line(img, P(0, k / 3), P(1, k / 3), INK, 1, cv2.LINE_AA)
        if 'axis' in m:
            x = m['axis']
            for y in range(0, h, 14):                                # a dashed axis
                cv2.line(img, (int(x * w), y), (int(x * w), min(h, y + 8)), ACC, 2, cv2.LINE_AA)
        if m.get('line'):
            x0, y0, x1, y1 = m['line']
            cv2.line(img, P(x0, y0), P(x1, y1), ACC, 2, cv2.LINE_AA)
        if m.get('vp'):
            for a in m['from']:
                cv2.line(img, P(*a), P(*m['vp']), ACC, 2, cv2.LINE_AA)
            cv2.circle(img, P(*m['vp']), 6, ACC, 2, cv2.LINE_AA)
        if m.get('rect'):
            x0, y0, x1, y1 = m['rect']
            cv2.rectangle(img, P(x0, y0), P(x1, y1), INK, 2, cv2.LINE_AA)
        if m.get('tri'):
            pts = np.array([P(*p) for p in m['tri']], np.int32)
            cv2.polylines(img, [pts], True, ACC, 2, cv2.LINE_AA)
        if m.get('dot'):
            cv2.circle(img, P(*m['dot']), int(m.get('r', 0.04) * w), ACC, 2, cv2.LINE_AA)
        if m.get('label'):
            anchor = m.get('rect') or m.get('shade') or (m['dot'] + m['dot'] if m.get('dot') else None)
            if anchor:
                label(img, m['label'], int(anchor[0] * w) + 6, int(anchor[1] * h) + 18)


def tile(img, title, note, width=854):
    h, w = img.shape[:2]
    band = np.full((64, w, 3), 18, np.uint8)
    cv2.putText(band, title, (12, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, ACC, 1, cv2.LINE_AA)
    cv2.putText(band, note, (12, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.46, INK, 1, cv2.LINE_AA)
    return np.vstack([img, band])


def main():
    spec = json.load(open(os.path.join(HERE, sys.argv[1])))
    video = os.path.join(HERE, spec['video'])
    tiles = []
    for f in spec['frames']:
        img = frame(video, f['t'])
        draw(img, f.get('marks', []))
        cv2.rectangle(img, (0, 0), (img.shape[1] - 1, img.shape[0] - 1), (18, 18, 18), 4)
        tiles.append(tile(img, f['title'], f['note']))
    cols = spec.get('cols', 2)
    while len(tiles) % cols:
        tiles.append(np.full_like(tiles[0], 18))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    out = os.path.join(HERE, sys.argv[2])
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('wrote', sys.argv[2], len(spec['frames']), 'frames')


if __name__ == '__main__':
    main()

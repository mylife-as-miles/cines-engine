"""Ink cels for the rollback. Run from the C1 v5 renderer.

Two extra poses (572 and 574) let the body buckle as the load shifts.
The original drawing puts the black ring across his legs at 576, yet his
torso still shows through the white stone. Paint out the interior in twelve
drawings until the hand and shoulder emerge from behind the right rim.
The coordinates refer to the retained 1920 by 1080 C1 take. Keep the
outside ink and the final impact intact.
"""
import cv2
import numpy as np


# Points along the brush edge. The bottom arc runs left to right through 586.
# From 588 the right arc runs upward, releasing first his hands, then his head.
_RIM = {
    576: [(1025, 686), (1075, 737), (1125, 757), (1175, 772), (1225, 777), (1280, 776)],
    578: [(1025, 687), (1075, 737), (1125, 758), (1175, 771), (1225, 777), (1280, 776)],
    580: [(1025, 722), (1075, 764), (1125, 778), (1175, 787), (1225, 787), (1280, 778)],
    582: [(1025, 751), (1075, 785), (1125, 795), (1175, 798), (1225, 795), (1280, 782)],
    584: [(1025, 776), (1075, 800), (1125, 807), (1175, 806), (1225, 799), (1280, 776)],
    586: [(1025, 792), (1075, 811), (1125, 815), (1175, 812), (1225, 797), (1280, 769)],
    588: [(1040, 811), (1120, 821), (1200, 794), (1280, 736), (1333, 675), (1359, 600), (1370, 534), (1345, 450)],
    590: [(1040, 835), (1100, 832), (1180, 804), (1245, 762), (1304, 675), (1326, 600), (1320, 524), (1292, 456)],
    592: [(1090, 833), (1165, 798), (1219, 752), (1271, 675), (1290, 600), (1284, 524), (1246, 446)],
    594: [(1060, 838), (1151, 800), (1210, 750), (1247, 675), (1265, 600), (1255, 524), (1212, 448)],
    596: [(1040, 839), (1124, 800), (1188, 750), (1218, 675), (1232, 600), (1215, 524), (1165, 459)],
    598: [(1040, 827), (1099, 800), (1150, 750), (1181, 675), (1190, 600), (1170, 524), (1125, 462)],
}


def _curve(points):
    # Interpolate the marked contour using the local tangents at each point.
    pts = np.asarray(points, np.float32)
    d = np.gradient(pts, axis=0)
    t = np.arange(0, 1, 0.05)[:, None]
    return np.concatenate([
        a + t * m + t**2 * (3*(b-a) - 2*m - p) + t**3 * (2*(a-b) + m + p)
        for a, b, m, p in zip(pts, pts[1:], d, d[1:])
    ])


def _stroke(frame, path, width):
    # Taper the repair back into the existing line at either end.
    t = np.linspace(0, 1, len(path))
    a = np.gradient(path, axis=0)
    normal = np.column_stack((-a[:, 1], a[:, 0])) / np.linalg.norm(a, axis=1)[:, None]
    w = (width * np.sin(np.pi*t)**0.75 * (1 + 0.05*np.sin(16*t)))[:, None]
    poly = np.vstack([path-w*normal, (path+w*normal)[::-1]])
    cv2.fillPoly(frame, [np.round(poly*16).astype(np.int32)], (17,)*3, lineType=cv2.LINE_AA, shift=4)


def _buckle(frame, n):
    """Two breakdowns about the waist before the stone crosses the figure."""
    patch = np.array([(1126, 670), (1170, 604), (1260, 508), (1365, 549),
                      (1366, 611), (1240, 672), (1181, 693)], np.int32)
    result = frame.copy()
    cv2.fillPoly(result, [patch], (255,)*3)
    # Isolate the upper-body ink and keep the original lower body planted.
    body = np.full_like(frame, 255)
    cv2.fillPoly(body, [patch], (0,)*3)
    body = cv2.max(body, frame)
    angle = {572: -10, 574: -34}[n]
    transform = cv2.getRotationMatrix2D((1151, 681), angle, 1.)
    body = cv2.warpAffine(body, transform, (1920, 1080), borderValue=(255,)*3)
    return cv2.min(result, body)


def fall(frame, n, circle):
    """Repaint even C1 frames. Use hand-marked edges in place of the circle fit."""
    if n in (572, 574):
        return _buckle(frame, n)
    if n not in _RIM:
        return frame
    frame = frame.copy()
    arc = _curve(_RIM[n])
    start = [(1122, 496), (1140, 623), (1060, 680)]
    if n <= 586:
        end = [(1224, 764), (1216, 736), (1362, 650), (1362, 516)]
    else:
        end = []
    mask = np.array(start + arc.tolist() + end, np.int32)
    cv2.fillPoly(frame, [mask], (255,)*3, lineType=cv2.LINE_AA)
    _stroke(frame, arc, 7 if n < 582 else 4)
    # Secondary, dry-brush streaks continue the loose arc inside the rim.
    d = np.gradient(arc, axis=0)
    inward = np.column_stack([d[:, 1], -d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
    length = len(arc)
    t = np.linspace(0, 1, length)
    curve = arc + inward * (19 + 3*np.sin(10*t))[:, None]
    _stroke(frame, curve[length//5:length//2], 1.9)
    _stroke(frame, curve[length//2+3:2*length//3], 1.2)
    return frame

"""Draw one widescreen storyboard panel with hand-authored paths.

Coordinates are 800 x 400, origin at the upper left. Use light fills behind
dark contours, then reserve the palest strokes for a few highlights. The seed
controls the tooth of the paper and pencil pressure, never the composition.
Requires NumPy and Pillow (10.1+ for scalable built-in lettering).

    from storyboard_pen import Pen

    pen = Pen(seed=42)
    pen.path("M-10 210 L260 98 485 221 712 119 825 185 V420 H-10 Z", f=192)
    with pen.at(410, 236, rot=-8):
        pen.oval(0, 0, 112, 62, f=68, w=4)
        pen.path("M-94 -11 Q-20 -69 84 -20", c=238, w=3)
    pen.finish().save("panel.png")
"""

import math
import random
import re
from contextlib import contextmanager

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


_TOKEN = re.compile(r"[a-zA-Z]|[-+]?(?:[0-9]*\.[0-9]+|[0-9]+\.?[0-9]*)(?:[Ee][+-]?[0-9]+)?")
_COUNTS = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "T": 2, "C": 6, "S": 4}


def _curve(start, args):
    """Sample the interior of a quadratic or cubic Bézier in local space."""
    x0, y0 = start
    x1, y1 = args[:2]
    x2, y2, x3, y3 = args[-4:]
    length = (math.hypot(x1 - x0, y1 - y0) + math.hypot(x2 - x1, y2 - y1)
              + math.hypot(x3 - x2, y3 - y2))
    steps = max(3, min(40, round(math.sqrt(length) * 1.6)))
    for i in range(1, steps):
        t = i / steps
        u = 1 - t
        if len(args) == 4:
            yield (u*u*x0 + 2*u*t*x1 + t*t*x3,
                   u*u*y0 + 2*u*t*y1 + t*t*y3)
        else:
            yield (u**3*x0 + 3*u*u*t*x1 + 3*t*t*u*x2 + t**3*x3,
                   u**3*y0 + 3*u*u*t*y1 + 3*t*t*u*y2 + t**3*y3)


def _subpaths(data):
    """Read the supported SVG commands, keeping subpaths separate."""
    residue = _TOKEN.sub("", data).replace(",", "").strip()
    if residue:
        raise ValueError(f"Unexpected characters in path: {residue[:25]!r}")
    tokens = _TOKEN.findall(data)
    i = 0
    x = y = 0
    points = []
    command = previous = None
    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
        if command is None or (previous is None and command.upper() != "M"):
            raise ValueError("Start a subpath with M or m")
        op = command.upper()
        if op == "Z":
            if points:
                x, y = points[0]
                yield points, True
                points = []
            previous, command = op, None
            continue
        if op not in _COUNTS:
            raise ValueError(f"Unsupported path command {command!r}")
        count = _COUNTS[op]
        values = tokens[i:i + count]
        if len(values) != count or any(v.isalpha() for v in values):
            raise ValueError(f"Expected {count} numbers after {command!r}")
        args = [float(v) for v in values]
        i += count
        if command.islower():
            for j in range(count):
                args[j] += y if j % 2 or op == "V" else x
        if op == "M":
            if points:
                yield points, False
            x, y = args
            points = [(x, y)]
            command = "l" if command.islower() else "L"
        else:
            if not points:
                points = [(x, y)]
            if op == "H":
                args = [args[0], y]
            elif op == "V":
                args = [x, args[0]]
            elif op in ("S", "T"):
                # A smooth curve reflects the preceding control point of its family.
                if previous in ("SC" if op == "S" else "TQ"):
                    args = [2*x - cx, 2*y - cy] + args
                else:
                    args = [x, y] + args
            if len(args) > 2:
                cx, cy = args[-4:-2]
                points.extend(_curve((x, y), args))
            x, y = args[-2:]
            points.append((x, y))
        previous = op
    if points:
        yield points, False


class Pen:
    """Grayscale drawing pen. Each fill is opaque, so draw from far to near.

    f is the fill, c the line value (0 black through 255 white). Set f=None
    for an open stroke or w=0 for a solid silhouette. The seeded pen.r
    stream is available for details such as falling snow or hatch spacing.
    Pass font as a local TTF or OTF filename for lettering in the drawing.
    """

    def __init__(self, seed=123, S=2, *, font=None):
        if not isinstance(S, int) or S < 1:
            raise ValueError("S must be a positive integer pixel scale")
        self.seed = seed
        self.S = S
        self.font = font
        self.r = random.Random(seed)
        # Drawing details remain stable if a contour gets a second pass.
        self._pressure = random.Random(seed + 14)
        self.im = Image.new("L", (800*S, 400*S), 250)
        self._draw = ImageDraw.Draw(self.im)
        self._matrix = (S, 0, 0, S, 0, 0)

    @contextmanager
    def at(self, x=0, y=0, s=1, rot=0, sy=None):
        """Nest local coordinates at x,y. Positive degrees turn clockwise.

        Scale both axes by s or supply a distinct sy. For a horizontal
        reflection, use s=-1, sy=1. Draw lettering outside mirrored groups.
        """
        old = self._matrix
        a, b, c, d, tx, ty = old
        if sy is None:
            sy = s
        u, v = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        self._matrix = ((a*u + b*v)*s, (-a*v + b*u)*sy,
                        (c*u + d*v)*s, (-c*v + d*u)*sy,
                        a*x + b*y + tx, c*x + d*y + ty)
        try:
            yield self
        finally:
            self._matrix = old

    def path(self, d, f=None, w=2.4, c=38):
        """Draw M L H V Q T C S Z paths, absolute or relative. Fill each separately."""
        for points, closed in _subpaths(d):
            self.stroke(points, f, w, c, closed)

    def poly(self, points, f=210, w=2.4, c=38):
        """Close and optionally fill a series of coordinate pairs."""
        self.stroke(points, f, w, c, True)

    def line(self, points, w=2.4, c=38):
        """Draw an open polyline with one pressure variation per stroke."""
        self.stroke(points, None, w, c, False)

    def oval(self, x, y, rx, ry, f=None, w=2.4, c=38, rot=0):
        """Ellipse about x,y with local radii rx,ry and clockwise rotation."""
        angle = math.radians(rot)
        cs, sn = math.cos(angle), math.sin(angle)
        count = max(12, min(90, int(math.sqrt(abs(rx) + abs(ry)) * 5)))
        points = []
        for i in range(count):
            theta = i * 2 * math.pi / count
            points.append((x + cs*rx*math.cos(theta) - sn*ry*math.sin(theta),
                           y + sn*rx*math.cos(theta) + cs*ry*math.sin(theta)))
        self.stroke(points, f, w, c, True)

    def stroke(self, points, f, w, c, closed):
        """Transform a contour, block in its value and vary its line weight."""
        a, b, u, v, tx, ty = self._matrix
        pts = [(x*a + y*b + tx, x*u + y*v + ty) for x, y in points]
        if len(pts) < 2:
            return
        if (all(x < -18 for x, _ in pts) or all(x > self.im.width + 18 for x, _ in pts)
                or all(y < -18 for _, y in pts) or all(y > self.im.height + 18 for _, y in pts)):
            return
        if f is not None and len(pts) > 2:
            self._draw.polygon(pts, int(f))
        if not w or c is None:
            return

        rng = self._pressure
        width = min(10*self.S, max(0.65, math.sqrt(abs(a*v - b*u)) * w))
        if closed:
            pts.append(pts[0])
        tone = max(0, min(255, int(c + rng.uniform(-10, 9))))
        weight = max(1, int(width * rng.uniform(0.73, 1.14) + 0.44))
        self._draw.line(pts, tone, width=weight, joint="curve")
        if width > 0.66*self.S:
            if rng.random() < 0.79:
                self._retrace(pts, width, tone, closed)
            if rng.random() < 0.61 and len(pts) > 3:
                start = rng.randint(0, len(pts) - 2)
                segment = pts[start:start + max(2, len(pts)//4)]
                self._draw.line(segment, tone, max(1, int(weight * 1.28)))

    def _retrace(self, pts, width, tone, closed):
        """Lay a lighter, slightly overshooting stroke along part of a contour."""
        rng = self._pressure
        dx = rng.uniform(-1.45, 1.45) * self.S
        dy = rng.uniform(-1.45, 1.45) * self.S
        tail = []
        for x, y in pts:
            dx += rng.uniform(-0.3, 0.3) * self.S
            dy += rng.uniform(-0.3, 0.3) * self.S
            tail.append((x + dx, y + dy))
        i = rng.randint(0, max(0, len(tail)//3 - 1))
        j = rng.randint(max(i + 2, len(tail)//2), max(i + 2, len(tail)))
        if not closed or len(pts) < 10:
            dx, dy = tail[1][0] - tail[0][0], tail[1][1] - tail[0][1]
            k = min(0.14, 8*self.S / (math.hypot(dx, dy) + 0.01))
            tail[0] = (tail[0][0] - k*dx, tail[0][1] - k*dy)
        faint = min(254, int(tone + (250 - tone)*rng.uniform(0.17, 0.61)))
        self._draw.line(tail[i:j], faint, max(1, int(0.32*width + 0.27)))

    def text(self, x, y, string, size=18, c=38, rot=0):
        """Center a short prop label, such as a switch or a call sign."""
        a, b, u, v, tx, ty = self._matrix
        pixels = max(3, round(size*math.sqrt(abs(a*v - b*u))))
        if self.font is not None:
            font = ImageFont.truetype(self.font, pixels)
        else:
            font = ImageFont.load_default(size=pixels)
        mask = Image.new("L", (int(font.getlength(string)+15), int(pixels*1.7)), 0)
        ImageDraw.Draw(mask).text((mask.width/2, mask.height/2), string, 255, font=font, anchor="mm")
        angle = -rot - math.degrees(math.atan2(u, a))
        mask = mask.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        corner = (round(x*a + y*b + tx - mask.width/2), round(x*u + y*v + ty - mask.height/2))
        self.im.paste(int(c), corner, mask)

    def finish(self):
        """Return a separate grayscale panel, 1600 x 800 at the default scale."""
        return _paper(self.im, self.seed)


def _paper(image, seed):
    """Vary the tooth, direction and pressure of graphite on the authored shapes."""
    rng = np.random.default_rng(seed)
    w, h = image.size

    def noise(period):
        grid = (max(2, round(h / period)), max(2, round(w / period)))
        patch = Image.fromarray(rng.standard_normal(grid, dtype=np.float32))
        return np.asarray(patch.resize((w, h), Image.Resampling.BICUBIC))

    def offset():
        return noise(27)*1.2 + noise(7)*0.57 + noise(1)*0.25

    def streaks(coordinates):
        # Shared pressure along each diagonal gives hatching a directional grain.
        band = coordinates.astype(np.int32)
        return rng.standard_normal(w*12, dtype=np.float32)[np.mod(band, 12*w)]

    y, x = np.indices((h, w), dtype=np.float32)
    grain, fine, medium, broad = noise(1), noise(4), noise(23), noise(77)
    u = (x + offset() + 0.5).clip(0, w - 1).astype(np.int32)
    v = (y + offset() + 0.5).clip(0, h - 1).astype(np.int32)
    density = 1 - np.asarray(image, dtype=np.float32)[v, u] / 251
    shadow = density.clip(0, 1)**1.25

    # Overlapping graphite passes. The second set of marks deepens shadows.
    p1 = x + 0.855*y + 1.23*medium + 3.58*broad + 0.28*grain + noise(8)*0.54
    p2 = x*0.93 - y*0.62 + noise(15)*1.17 + noise(50)*4 + 0.33*grain
    first, second = streaks(p1 + 4), streaks(p2 + 2)
    hatch = (first.clip(-1.62, 1.8)*0.70 + np.cos(p1*1.05)*0.33
             + streaks(p1/4 + fine*0.05)*0.27) * (0.85 + noise(34)*0.65).clip(0, 1.4)
    cross = (np.maximum(0, np.sin(p2*0.87))**4 + 0.33*second.clip(-2, 2))
    cross *= (0.73 + noise(51)*0.63).clip(0, 1.15)

    # Leave faint construction marks close to hard edges.
    edge = (np.asarray(image.filter(ImageFilter.MaxFilter(5)), dtype=np.float32)
            - np.asarray(image.filter(ImageFilter.MinFilter(3)), dtype=np.float32))
    edge = (edge/241).clip(0, 1)
    ghost = edge[(v + 4*medium + 7*broad).clip(0, h-1).astype(np.int32),
                 (u + 4*fine + 6*medium).clip(0, w-1).astype(np.int32)]
    dark = (shadow*2.6).clip(0, 1)
    value = (shadow**1.19)*(0.842 + 0.033*medium + 0.03*broad + 0.028*fine)
    value += 0.155*dark*hatch
    value += 0.20*shadow*cross
    value += ghost*0.20 + edge[v, u]*0.13
    value += grain*(0.012 + (shadow*1.2).clip(0, 0.68)*0.098) + noise(3)*0.03*dark
    smudge = Image.fromarray((shadow*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    value += np.asarray(smudge, dtype=np.float32) * (0.066/255)
    return Image.fromarray((250 - 241*value).clip(8, 255).astype(np.uint8))

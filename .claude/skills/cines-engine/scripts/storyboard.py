#!/usr/bin/env python3
"""Check a locked shot list, then letter, paginate and export pencil storyboards.

See references/storyboards.md and examples/pencil. Validation uses the Python
standard library. Rendering takes either a trusted local drawing module or an
existing folder of clean 2:1 PNG drawings. No network or model calls.
"""
import argparse
import csv
from itertools import groupby
import json
import math
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
import zlib

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets/fonts/caveat/Caveat_700Bold.ttf"
PAGE = (820, 704)
PANEL = (379, 189.5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def string(value):
    return isinstance(value, str) and bool(value.strip())


def read_plan(source, layout):
    """The source owns words and time. The layout owns staging and arrows."""
    film = json.loads(source.read_text(encoding="utf-8-sig"))
    sequences = json.loads(layout.read_text(encoding="utf-8-sig"))
    require(isinstance(film, dict) and string(film.get("title")), "Missing film title")
    for key in ("fps", "frames"):
        require(type(film.get(key)) is int and film[key] > 0, f"Expected positive integer {key}")
    require(isinstance(film.get("shots"), list) and film["shots"], "No shots")
    require(isinstance(sequences, list) and sequences, "No sequences")
    shots = {}
    cursor = 0
    for shot in film["shots"]:
        sid = shot["id"]
        require(isinstance(sid, str) and re.fullmatch(r"[0-9]+", sid) and sid not in shots,
                f"Use unique numeric string IDs, got {sid!r}")
        require(type(shot["in"]) is int and type(shot["out"]) is int
                and shot["in"] == cursor and shot["out"] > cursor,
                f"Shot {sid} must start at frame {cursor} and have positive duration")
        require(string(shot.get("action")), f"Missing action on {sid}")
        require(shot.get("kind", "drawing") in ("drawing", "black", "title"), f"Check kind on {sid}")
        lines = shot.setdefault("dialogue", [])
        require(isinstance(lines, list) and all(isinstance(line, list) and len(line) == 2
                and all(map(string, line)) for line in lines), f"Expected [speaker, words] pairs on {sid}")
        cursor = shot["out"]
        shots[sid] = shot
    require(cursor == film["frames"], f"Timeline ends at {cursor}, expected {film['frames']}")
    order = []
    pages = []
    for seq in sequences:
        require(string(seq.get("name")) and isinstance(seq.get("panels"), list) and seq["panels"],
                "Each sequence needs a name and panels")
        panels = seq["panels"]
        for sid, group in groupby(panels, lambda p: p["shot"]):
            require(sid in shots, f"Unknown shot {sid!r}")
            order.append(sid)
            versions = list(group)
            require(len(versions) <= 26, f"Too many drawings for {sid}")
            source_lines = shots[sid]["dialogue"]
            used = 0
            for i, panel in enumerate(versions):
                key = sid if len(versions) == 1 else sid + chr(97 + i)
                require(not set(panel).difference({"shot", "beat", "arrows", "lines"}),
                        f"Unexpected panel field at {key}. Keep dialogue and timing in the shot list")
                require(string(panel.get("beat")), f"Describe the visible change in {key}")
                marks = panel.get("arrows", [])
                require(isinstance(marks, list), f"Expected a list of arrows on {key}")
                for mark in marks:
                    require(isinstance(mark, list) and len(mark) == 4 and
                            all(type(x) in (int, float) and 0 <= x <= lim for x, lim in
                                zip(mark, (800, 400, 800, 400))) and math.dist(mark[:2], mark[2:]) >= 24,
                            f"Bad arrow in {key}. Use [x1,y1,x2,y2] in an 800 x 400 frame")
                if shots[sid].get("kind") == "black":
                    require(not marks, "Keep the blackout clear")
                count = panel.get("lines", len(source_lines) - used if i == len(versions)-1 else 0)
                require(type(count) is int and 0 <= count <= len(source_lines) - used,
                        f"Too many dialogue cues assigned to {key}")
                panel.update(key=key, cues=source_lines[used:used+count])
                used += count
            require(used == len(source_lines), f"Unassigned dialogue on {sid}")
        # Keep the sequence intact. A seventh drawing starts a continuation sheet.
        for start in range(0, len(panels), 6):
            pages.append((seq["name"], panels[start:start+6]))
        seq["start"] = shots[panels[0]["shot"]]["in"]
        seq["end"] = shots[panels[-1]["shot"]]["out"]
    require(order == list(shots), "Cover each shot exactly once in script order. Keep its drawings together")
    return film, sequences, pages


def timecode(frame, fps):
    seconds, remainder = divmod(frame, fps)
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}" + (f"+{remainder:02d}f" if remainder else "")


def shot_list(path, film, sequences):
    """One row per source shot, irrespective of its number of drawings."""
    shots = {s["id"]: s for s in film["shots"]}
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Sequence", "Shot", "Panels", "FPS", "In frame", "Out frame (exclusive)",
                         "Action", "Dialogue", "Lens", "Framing", "Camera", "Sound", "Staging"])
        for seq in sequences:
            for sid, group in groupby(seq["panels"], lambda p: p["shot"]):
                panels = list(group)
                shot = shots[sid]
                writer.writerow([seq["name"], sid, ", ".join(p["key"] for p in panels),
                                 film["fps"], shot["in"], shot["out"], shot["action"],
                                 "\n".join(w for pair in shot["dialogue"] for w in pair),
                                 *(shot.get(k, "") for k in ("lens", "framing", "camera", "sound")),
                                 "\n".join(p["beat"] for p in panels)])


def arrow(pdf, start_x, start_y, end_x, end_y):
    """Paper-filled motion mark with a narrow halo over dark pencil."""
    dx, dy = end_x - start_x, end_y - start_y
    length = math.hypot(dx, dy)
    r = min(5.1, length/17)
    head = length - 5.6*r
    pdf.saveState()
    pdf.translate(start_x, 400-start_y)
    pdf.rotate(math.degrees(math.atan2(-dy, dx)))
    pdf.setLineJoin(1)
    path = pdf.beginPath()
    path.moveTo(0, 0)
    path.curveTo(head*.3, r*1.7, head*.7, r*1.6, head, r)
    path.lineTo(head-r, r*2.7)
    path.lineTo(length, 0)
    path.lineTo(head-r, -r*2.7)
    path.lineTo(head, -r)
    path.curveTo(head*.6, -.5*r, head*.25, -.7*r, 0, 0)
    path.close()
    pdf.setFillGray(1)
    for width, gray in ((4.5, 1), (2.4, .11)):
        pdf.setLineWidth(width)
        pdf.setStrokeGray(gray)
        pdf.drawPath(path, stroke=1, fill=1)
    pdf.restoreState()


def draw_text(pdf, x, y, runs, available, key):
    """Fit one caption. Reject missing glyphs and tiny text instead of clipping."""
    from reportlab.pdfbase import pdfmetrics
    width = sum(pdfmetrics.stringWidth(t, font, size) for t, font, size in runs)
    ratio = min(1, available/max(1, width))
    require(ratio >= .7, f"{key} is too long. Spread whole cues across panels or use --picture-only")
    for text, font, size in runs:
        if font == "Pencil":
            glyphs = pdfmetrics.getFont(font).face.charToGlyph
            require(all(glyphs.get(ord(c)) for c in text),
                    f"{key} needs a font with coverage for its lettering. Pass --font")
        pdf.setFont(font, size*ratio)
        pdf.drawString(x, y, text)
        x += pdfmetrics.stringWidth(text, font, size*ratio)


def render_page(pdf, index, total, title, name, span, panels, directory, picture_only):
    from reportlab.lib.utils import ImageReader
    from PIL import Image
    from io import BytesIO

    width, height = PAGE
    pw, ph = PANEL
    pdf.bookmarkPage(f"s{index}")
    pdf.addOutlineEntry(f"{index:02}   {name}   {span}", f"s{index}")
    pdf.setFillGray(.09)
    pdf.setStrokeGray(.15)
    draw_text(pdf, 23, height-26, [(title, "Pencil", 21)], 289, "Title")
    draw_text(pdf, 330, height-26, [(name, "Pencil", 20)], 240, "Sequence")
    pdf.setFont("Courier", 10.5)
    pdf.drawRightString(width-80, height-25, span)
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawRightString(width-23, height-25, f"{index:02}/{total:02}")
    pdf.setLineWidth(.6)
    pdf.line(23, height-34, width-23, height-34)
    for i, panel in enumerate(panels):
        x, y = 23 + (i % 2)*395, height - 45 - ph - (i//2)*218
        key = panel["key"]
        with Image.open(directory / f"{key}.png") as image:
            jpeg = BytesIO()
            image.resize((1260, 630), Image.Resampling.LANCZOS).save(jpeg, "JPEG", quality=80)
            pdf.drawImage(ImageReader(jpeg), x, y, pw, ph)
        pdf.saveState()
        pdf.translate(x, y)
        pdf.scale(pw/800, ph/400)
        clip = pdf.beginPath()
        clip.rect(0, 0, 800, 400)
        pdf.clipPath(clip, stroke=0)
        for mark in panel.get("arrows", []):
            arrow(pdf, *mark)
        pdf.restoreState()
        pdf.setLineWidth(1.1)
        pdf.rect(x, y, pw, ph)
        label = key.upper()
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(x, y-15, label)
        if not picture_only:
            runs = []
            for actor, words in panel["cues"]:
                if runs:
                    runs.append(("   ", "Pencil", 15))
                runs += [(actor + "  ", "Pencil", 12), (words, "Pencil", 15)]
            indent = max(34, 10 + pdf.stringWidth(label, "Helvetica-Bold", 11))
            draw_text(pdf, x+indent, y-15, runs, pw-indent, key)
    pdf.showPage()


def build(film, sequences, pages, config, directory):
    import pymupdf
    from PIL import Image
    from reportlab import rl_config
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas

    rl_config.useA85 = False
    pdfmetrics.registerFont(TTFont("Pencil", str(config.font)))
    panels = directory / "panels"
    panels.mkdir()
    sheets = directory / "sheets"
    sheets.mkdir()
    shot_list(directory / "shots.csv", film, sequences)
    if config.artist:
        from storyboard_pen import Pen
        # Only load explicitly selected, trusted drawing code. JSON is data.
        draw = runpy.run_path(str(config.artist))["draw"]
    shots = {s["id"]: s for s in film["shots"]}
    pdf_path = directory / "storyboard.pdf"
    pdf = Canvas(str(pdf_path), pagesize=PAGE, invariant=1, pageCompression=1)
    pdf.setTitle(film["title"])
    for n, (name, group) in enumerate(pages, 1):
        for panel in group:
            key = panel["key"]
            kind = shots[panel["shot"]].get("kind")
            if kind == "black" and (config.artist or not (config.images / f"{key}.png").exists()):
                image = Image.new("L", (1600, 800), 0)
            elif config.artist:
                pen = Pen(seed=41+zlib.crc32(key.encode()), font=str(config.font))
                draw(pen, key)
                require(pen.im.getextrema()[0] != pen.im.getextrema()[1], f"Undrawn panel {key}")
                image = pen.im if kind == "title" else pen.finish()
            else:
                with Image.open(config.images / f"{key}.png") as source:
                    require(source.format == "PNG" and source.mode == "L" and source.width == 2*source.height,
                            f"Supply a grayscale 2:1 PNG for {key}")
                    image = source.copy()
            lo, hi = image.getextrema()
            if kind == "black":
                require(hi <= 16, f"Expected a black plate for {key}")
            else:
                require(lo != hi, f"Blank panel {key}")
            image.save(panels / f"{key}.png")
        first = shots[group[0]["shot"]]["in"]
        last = shots[group[-1]["shot"]]["out"]
        span = " - ".join(timecode(t, film["fps"]) for t in (first, last))
        render_page(pdf, n, len(pages), film["title"], name, span, group, panels, config.picture_only)
    pdf.save()
    with pymupdf.open(pdf_path) as doc:
        require(len(doc) == len(pages), "PDF page count changed")
        for i, page in enumerate(doc, 1):
            page.get_pixmap(matrix=pymupdf.Matrix(2, 2), colorspace=pymupdf.csGRAY).save(
                sheets / f"{i:02}.jpg", jpg_quality=93)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("shots", type=Path)
    cli.add_argument("panels", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="validate inputs only")
    mode.add_argument("--artist", type=Path, help="trusted local Python file defining draw(p, key)")
    mode.add_argument("--images", type=Path, help="folder of clean grayscale PNGs")
    cli.add_argument("--out", type=Path, help="new directory to publish after a successful build")
    cli.add_argument("--font", type=Path, default=FONT, help="local TrueType lettering font")
    cli.add_argument("--picture-only", action="store_true", help="omit spoken lines from sheets only")
    args = cli.parse_args()
    try:
        film, sequences, pages = read_plan(args.shots, args.panels)
        counts = ((len(film["shots"]), "shot"), (sum(len(s["panels"]) for s in sequences), "panel"),
                  (len(sequences), "sequence"), (len(pages), "sheet"), (film["frames"], "frame"))
        summary = ", ".join(f"{n} {unit}" + ("s" if n != 1 else "") for n, unit in counts)
        print(f"{summary} ({timecode(film['frames'], film['fps'])})")
        if args.check:
            return
        require(args.out is not None, "Pass --out with a new output directory")
        require(not args.out.exists(), f"{args.out} already exists. Choose a fresh output directory")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.out.parent) as temp:
            stage = Path(temp) / "board"
            stage.mkdir()
            build(film, sequences, pages, args, stage)
            stage.rename(args.out)
        print(args.out / "storyboard.pdf")
    except (ValueError, OSError, KeyError, TypeError, ImportError, AttributeError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()

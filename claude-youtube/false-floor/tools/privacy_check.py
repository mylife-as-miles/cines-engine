#!/usr/bin/env python3
"""Before a commit or a delivery: does anything carry a name or place that must not appear?

    PRIVATE_WORDS=~/private_words.txt python3 privacy_check.py [FILE ...]

With no files it checks everything git would commit (changed and new files). The word list is a private file OUTSIDE the
repository, one per line:   girl's first name = ...        (the part before "=" is all that is ever printed)
Text files are read line by line, every file path is checked, and pictures and films are read with tesseract (one frame a
second). A hit prints the file, the place and the kind of word, never the word. Exit 0 clean, 1 hits, 2 could not check.
OCR misses small, slanted or moving lettering: still look at the frames."""
import os, re, subprocess, sys, tempfile
from pathlib import Path

PICTURES, FILMS = {".png", ".jpg", ".jpeg", ".webp"}, {".mp4", ".mov", ".mkv", ".webm"}


def stop(why):
    print("privacy check NOT run:", why)
    raise SystemExit(2)


def words():
    p = os.environ.get("PRIVATE_WORDS")
    if not p or not Path(p).expanduser().is_file():
        stop("set PRIVATE_WORDS to your private word list")
    out = []
    for n, line in enumerate(Path(p).expanduser().read_text(encoding="utf8").splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            kind, _, word = (x.strip() for x in line.partition("="))
            if not word:                                             # a line skipped in silence is a word nobody checks
                stop(f"line {n} of the word list is not 'kind = word'")
            else:
                pattern = r"[\s_\-]*".join(re.escape(part) for part in word.split())
                out.append((kind, re.compile(r"(?<![^\W\d_])" + pattern + r"(?![^\W\d_])", re.I)))
    return out or stop("the word list is empty")


def changed():
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
    r = subprocess.run(["git", "-C", top, "ls-files", "-z", "-mo", "--exclude-standard"], capture_output=True, text=True, check=True).stdout
    s = subprocess.run(["git", "-C", top, "diff", "--cached", "--name-only", "-z"], capture_output=True, text=True, check=True).stdout
    return sorted({os.path.join(top, f) for f in (r + s).split("\0") if f and os.path.exists(os.path.join(top, f))})


def ocr(image):
    r = subprocess.run(["tesseract", str(image), "-", "--psm", "11"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else stop("tesseract failed")


def lines(path):
    """(where, text) pairs of one file"""
    ext = path.suffix.lower()
    if ext in PICTURES:
        yield "picture", ocr(path).replace("\n", " ")
    elif ext in FILMS:
        with tempfile.TemporaryDirectory() as d:
            if subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vf", "fps=1", f"{d}/%05d.png"]).returncode:
                stop("ffmpeg failed")
            for i, f in enumerate(sorted(Path(d).iterdir())):
                yield f"{i // 60}:{i % 60:02d}", ocr(f).replace("\n", " ")
    else:
        data = path.read_bytes()
        if b"\0" not in data[:4096]:
            yield from enumerate(data.decode("utf8", errors="replace").splitlines(), 1)


def main():
    W, hits = words(), 0
    files = sys.argv[1:] or changed()
    for f in files:
        path = Path(f)
        if not path.is_file():
            stop(f"no such file: {f}")
        for where, text in [("its path", str(path)), *lines(path)]:
            for kind, rx in W:
                n = len(rx.findall(text))
                if n:
                    hits += n
                    shown = "<path>" if where == "its path" else str(path)
                    print(f"{shown}: {where}: {kind} x{n}")
    print(f"privacy check: {len(W)} words, {len(files)} files, {hits} hits")
    raise SystemExit(1 if hits else 0)


if __name__ == "__main__":
    main()

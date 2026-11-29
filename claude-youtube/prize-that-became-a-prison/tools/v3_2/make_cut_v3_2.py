#!/usr/bin/env python3
"""Animatic v3.2: cut_v3.json with the 16 GPU renders of package 2 in place of the 2.5D plate moves they were made for
(design/GPU_PACKAGE_2.md). Writes design/edit/cut_v3_2.json; the voice clock, the type, the cards and the sound stay.

Rules: a render replaces a shot only at the render's own framing or a mild crop of it (z <= 1.3); close inserts (z >= 1.6),
both sides of a "continue" match cut, 07-01 (M6 cannot play backwards) and the chapter 5 pool shots (the letter must not
appear before 07-14) keep their plates. A render is never stretched or held: where a shot is longer than its render,
the neighbouring cut moves (05-06 starts 1.1 s sooner, 08-17 0.4 s later) or the shot is split (07-14b, the testimony
card on the dark ground)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FPS, W, H = 24, 1920, 1080
cut = json.load(open(ROOT / "design/edit/cut_v3.json"))
voice = {v["id"]: v for v in json.load(open(ROOT / "design/edit/EDL_v3.json"))["voice"]}

def crop(z=1.0, c=(0.5, 0.5)):
    w = W / z
    x = min(max(0.0, c[0] * W - w / 2), W - w)
    y = min(max(0.0, c[1] * H - w * 9 / 32), H - w * 9 / 16)
    return [round(x, 1), round(y, 1), round(w, 1)]

# B7: the slam (render frame 71, index 70) lands on the far door sound at 04.12@0.7; the shot starts at 04.12@0.5
sp = voice["04.12"]["speech"] or (voice["04.12"]["end"] - voice["04.12"]["start"])
b7_src = round(70 / FPS - 0.2 * sp, 3)

# id: (render, src seconds, zoom, centre)
R = {
    "00-26": ("M7", 3.0, 1.0, None), "07-05b": ("M7", 0.2, 1.0, None),
    "05-05": ("M1", 0.0, 1.0, None), "09-10": ("M1", 2.9, 1.0, None),
    "07-08": ("M2", 0.0, 1.0, None), "08-01": ("M2", 1.0, 1.0, None), "08-08": ("M2", 4.0, 1.0, None),
    "08-13": ("M2", 5.6, 1.0, None),
    "07-11b": ("M3", 1.0, 1.0, None), "08-03": ("M3", 0.0, 1.3, (0.62, 0.45)), "08-06": ("M3", 0.5, 1.0, None),
    "08-16b": ("M4", 0.4, 1.12, (0.52, 0.5)),
    "07-14": ("M5", 0.0, 1.0, None),
    "07-18": ("M6", 4.6, 1.3, (0.5, 0.6)), "08-17": ("M6", 0.0, 1.0, None),
    "09-20": ("M8", 0.4, 1.0, None),
    "00-02": ("B2", 3.55, 1.0, None), "01-20": ("B1", 1.0, 1.0, None),
    "01-30b": ("B4", 0.0, 1.2, (0.55, 0.5)), "02-01": ("B4", 0.8, 1.0, None),
    "03-07": ("B5a", 1.5, 1.0, None), "03-18": ("B5b_rev", 0.6, 1.0, None),
    "04-08": ("B6", 0.9, 1.0, None), "04-18b": ("B3", 0.5, 1.0, None), "04-21": ("B7", b7_src, 1.0, None),
}
PLATE_KEYS = ("plate", "move", "speed", "pace", "gain", "z", "c", "zoom", "parallax", "pct", "continue")
done = set()
for ch in cut["chapters"]:
    out = []
    for s in ch["shots"]:
        if s["id"] in R:
            r, src, z, c = R[s["id"]]
            t = {k: v for k, v in s.items() if k not in PLATE_KEYS}
            t.update({"clip": "R-" + r, "src": src, "crop": crop(z, c or (0.5, 0.5)), "grade": "none",
                      "was": f"{s.get('plate')} {s.get('move', '')}".strip()})
            out.append(t); done.add(s["id"])
            if s["id"] == "07-14":                    # the render ends on the letter; Tim's words go on over the ground
                out.append({"id": "07-14b", "at": "07.T4+17.80", "ground": True, "card": s.get("card", True), "seed": 7})
            continue
        if s["id"] == "05-06":
            s = {**s, "at": "05.03@0.84-1.1"}
        if s["id"] == "08-17":
            pass
        out.append(s)
    ch["shots"] = out
for ch in cut["chapters"]:                            # 08-17 (render, set above) starts 0.4 s later: M6 is 10.83 s long
    for s in ch["shots"]:
        if s["id"] == "08-17":
            s["at"] = "08.08+0.40"
missing = set(R) - done
assert not missing, missing
cut["paths"] = {**cut["paths"], "edl_json": "design/edit/EDL_v3_2.json", "edl_md": "design/edit/EDL_v3_2.md",
                "film": "out/film/animatic_v3_2.mp4", "srt": "out/film/animatic_v3_2.srt", "sheets": "out/film/sheets_v3_2"}
cut["note_v3_2"] = __doc__
(ROOT / "design/edit/cut_v3_2.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("cut_v3_2.json:", len(done), "shots on GPU renders; B7 src", b7_src)

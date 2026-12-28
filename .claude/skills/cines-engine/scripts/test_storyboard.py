"""Run with python3 .claude/skills/cines-engine/scripts/test_storyboard.py."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import storyboard


DEMO = Path(__file__).resolve().parents[1] / "examples" / "pencil"
KEYS = ["01", "02a", "02b", "03", "04", "05"]


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "shots.json"
        self.layout = self.root / "panels.json"
        self.film = json.loads((DEMO / "shots.json").read_text(encoding="utf-8"))
        self.shots = self.film["shots"]
        self.sequences = json.loads((DEMO / "panels.json").read_text(encoding="utf-8"))
        self.panels = self.sequences[0]["panels"]

    def plan(self):
        self.source.write_text(json.dumps(self.film), encoding="utf-8")
        self.layout.write_text(json.dumps(self.sequences), encoding="utf-8")
        return storyboard.read_plan(self.source, self.layout)

    def test_extra_drawing_keeps_shot_timing_and_cues(self):
        film, sequences, pages = self.plan()
        self.assertEqual((len(film["shots"]), len(pages)), (5, 1))
        self.assertEqual((sequences[0]["start"], sequences[0]["end"]), (0, 288))
        panels = pages[0][1]
        self.assertEqual([p["key"] for p in panels], KEYS)
        self.assertEqual(panels[1]["cues"], [])
        self.assertEqual(panels[2]["cues"], self.shots[1]["dialogue"])

    def test_gap_overlap_and_changed_runtime(self):
        for shift in (-1, 1):
            with self.subTest(shift=shift), self.assertRaises(ValueError):
                self.shots[1]["in"] = self.shots[0]["out"] + shift
                self.plan()
        self.shots[1]["in"] = self.shots[0]["out"]
        self.film["frames"] += 1
        with self.assertRaises(ValueError):
            self.plan()

    def test_unique_source_ids(self):
        self.shots[1]["id"] = self.shots[0]["id"]
        with self.assertRaises(ValueError):
            self.plan()

    def test_reordered_missing_and_repeated_shots(self):
        original = self.panels[:]
        for order in ([0, 1, 2, 4, 3, 5], [0, 1, 2, 4, 5], [0, 1, 2, 3, 4, 5, 0]):
            with self.subTest(order=order), self.assertRaises(ValueError):
                self.panels[:] = [original[i] for i in order]
                self.plan()

    def test_missing_extra_and_overwritten_dialogue(self):
        original = self.panels[2]
        for edit in ({"lines": 0}, {"lines": 2}, {"dialogue": []}):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.panels[2] = {**original, **edit}
                self.plan()

    def test_seventh_panel_continues_same_shot(self):
        self.panels.append({"shot": "05", "beat": "The light clears the hull."})
        _, sequences, pages = self.plan()
        self.assertEqual([name for name, _ in pages], [sequences[0]["name"]] * 2)
        self.assertEqual([len(group) for _, group in pages], [6, 1])
        self.assertEqual([p["key"] for _, group in pages for p in group], KEYS[:-1] + ["05a", "05b"])
        self.assertEqual(sequences[0]["end"], self.film["frames"])

    def test_seeded_artist_and_clean_source(self):
        from runpy import run_path
        from storyboard_pen import Pen

        draw = run_path(str(DEMO / "artist.py"))["draw"]
        samples = []
        for _ in range(2):
            pen = Pen(seed=32, S=1)
            draw(pen, "02b")
            before = pen.im.tobytes()
            image = pen.finish()
            self.assertEqual(image.size, (800, 400))
            self.assertEqual(image.mode, "L")
            self.assertEqual(before, pen.im.tobytes())
            self.assertNotEqual(before, image.tobytes())
            samples.append(image.tobytes())
        self.assertEqual(*samples)

    def test_bad_arrows_and_blackout(self):
        for mark in ([-1, 140, 96, 140], [200, 400, 200, 412], [50, 50, 51, 51]):
            with self.subTest(mark=mark), self.assertRaises(ValueError):
                self.panels[0]["arrows"] = [mark]
                self.plan()
        self.panels[0]["arrows"] = [[24, 120, 74, 120]]
        self.shots[0]["kind"] = "black"
        with self.assertRaisesRegex(ValueError, "blackout"):
            self.plan()

    def test_images_and_picture_only(self):
        import pymupdf
        from PIL import Image

        self.plan()
        for i, key in enumerate(KEYS):
            image = Image.new("L", (80, 40), 245)
            image.paste(20, (i, 5, i+15, 25))
            image.save(self.root / f"{key}.png")
        for mode in ([], ["--picture-only"]):
            with self.subTest(mode=mode):
                out = self.root / ("silent" if mode else "lettered")
                command = [sys.executable, storyboard.__file__, self.source, self.layout,
                           "--images", self.root, "--out", out, *mode]
                result = subprocess.run(command, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(sorted(p.stem for p in (out / "panels").glob("*.png")), KEYS)
                with Image.open(out / "sheets" / "01.jpg") as sheet:
                    sheet.verify()
                with (out / "shots.csv").open(encoding="utf-8-sig", newline="") as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual([r["Shot"] for r in rows], [s["id"] for s in self.shots])
                self.assertEqual(rows[1]["Panels"], "02a, 02b")
                with pymupdf.open(out / "storyboard.pdf") as pdf:
                    self.assertEqual(len(pdf), 1)
                    text = pdf[0].get_text()
                for row, shot in zip(rows, self.shots):
                    self.assertEqual(int(row["In frame"]), shot["in"])
                    self.assertEqual(int(row["Out frame (exclusive)"]), shot["out"])
                    cues = shot.get("dialogue", [])
                    self.assertEqual(row["Dialogue"], "\n".join(t for pair in cues for t in pair))
                    for _, words in cues:
                        self.assertEqual(text.count(words), 0 if mode else 1)


if __name__ == "__main__":
    unittest.main()

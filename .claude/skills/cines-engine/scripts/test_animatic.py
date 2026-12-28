"""Unit and FFmpeg round-trip tests for the shared pencil edit."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

import animatic as edit
from animatic_mix import mix
from PIL import Image

DEMO = Path(__file__).resolve().parents[1]/"examples/pencil"


class AnimaticTests(unittest.TestCase):
    def setUp(self):
        self.film, self.seq, _ = edit.read_plan(DEMO/"shots.json", DEMO/"panels.json")
        self.clock = edit.rows(DEMO/"timing.csv")
        self.lines = edit.rows(DEMO/"cues.csv")

    def test_cut_clock(self):
        plan = edit.schedule(self.film, self.seq, self.clock)
        self.assertEqual([b-a for _, a, b, _ in plan], [48, 42, 54, 24, 48, 72])
        for field, value in [("in_frame", "91"), ("panel", "02a"), ("shot", "03"),
                             ("camera", "Wrong"), ("out_frame_exclusive", "145")]:
            bad = self.clock.copy()
            bad[2] = dict(bad[2], **{field: value})
            with self.assertRaises(ValueError):
                edit.schedule(self.film, self.seq, bad)

    def test_cue_lock(self):
        for key, value in [("Speaker", "X"), ("Line", "There you are!"), ("Out", "8")]:
            bad = [dict(self.lines[0], **{key: value}), self.lines[1]]
            with self.assertRaises(ValueError):
                edit.subtitles(self.film, bad)
        self.film["shots"][1]["dialogue"].append(["CREW", "Yes."])
        self.lines.insert(1, dict(Shot="2", Speaker="CREW", Line="Yes.", In=5, Out=5.7))
        self.assertIn(" --> 00:00:05,000\nThere you are.", edit.subtitles(self.film, self.lines))

    def test_layers_and_bounds(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            Image.new("RGB", (80, 40), "white").save(folder/"01.png")
            cut = Image.new("RGBA", (80, 40))
            cut.paste("black", (32, 12, 45, 31))
            cut.save(folder/"actor.png")
            move = {"layers": [{"file": "actor.png", "depth": 1.2, "travel": [.1, 0]}]}
            item = ("01", 2, 4, "drawing")
            one, two = edit.frames(folder, item, move, [70, 30])
            self.assertNotEqual(one, two)
            move["keys"] = [[0, .7, .5, 1]]
            with self.assertRaisesRegex(ValueError, "Outside"):
                list(edit.frames(folder, item, move, [70, 30]))

    def test_sample_placement_and_post_mix_silence(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            with wave.open(str(folder/"tap.wav"), "wb") as f:
                f.setparams((1, 2, 48000, 0, "NONE", ""))
                f.writeframes(bytes([7, 0])*20)
            clips = [{"file": "tap.wav", "sample": 1995}, {"file": "tap.wav", "frame": 1}]
            mix({"clips": clips, "silence": [[1, 2]]}, 24, 3, folder, folder/"mix.wav")
            with wave.open(str(folder/"mix.wav"), "rb") as f:
                f.setpos(1995)
                self.assertEqual(f.readframes(6), bytes([7, 0])*10+bytes(4))
            clips[0]["sample"] = 5999
            with self.assertRaisesRegex(ValueError, "overruns"):
                mix({"clips": clips}, 24, 3, folder, folder/"overflow.wav")

    def test_encoded_delivery(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            for row in self.clock:
                Image.linear_gradient("L").save(folder/(row["panel"]+".png"))
            self.film["shots"][0]["kind"] = "black"
            (folder/"shots.json").write_text(json.dumps(self.film))
            (folder/"edit.json").write_text('{"size":[210,90],"silence":[[0,48]]}')
            with wave.open(str(folder/"mix.wav"), "wb") as f:
                f.setparams((2, 2, 48000, 0, "NONE", ""))
                f.writeframes(bytes(12*48000*4))
            out = folder/"review"
            subprocess.run([sys.executable, edit.__file__, folder/"shots.json", DEMO/"panels.json",
                            DEMO/"timing.csv", folder/"edit.json", "--art", folder, "--out", out,
                            "--mix", folder/"mix.wav", "--cues", DEMO/"cues.csv"], check=True)
            stats = json.loads((out/"checks.json").read_text())
            self.assertEqual((stats["black_frames"], stats["dialogue"]), (48, 2))
            self.film["shots"][0].pop("kind")
            with self.assertRaisesRegex(ValueError, "Black hold mismatch"):
                edit.audit(out/"animatic.mp4", self.film, edit.subtitles(self.film, self.lines),
                           [210, 90], [])


if __name__ == "__main__":
    unittest.main()

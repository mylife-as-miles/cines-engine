"""One passage of a real voice as a plan for voice.html (the last film's tools/voice_cards.py does this for a whole edit list).

    <gfx python> gfx/voice_plan.py words.json plan.json [recording.wav]

words.json: {"pages": ["I was attacked / by a wild dog."], "words": [["I", 0.2], ...], "side": "left", ...page settings}. " / " breaks a
line, *stars* make it heavy. The words are only what the voice says, in order; times in seconds of the recording. The clock of the
page starts one second before the recording."""
import json
import subprocess
import sys
import numpy as np

B64, PER, PRE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", 48, 1.0


def loudness(wav):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32); n = 1000
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[k * n:(k + 1) * n] ** 2)) + 1e-9) for k in range(len(x) // n)]); a = np.clip((db - np.percentile(db, 99) + 26) / 26, 0, 1) ** 1.5
    return "".join(B64[int(round(v * 63))] for v in a)


def plan(d, wav=None):
    w, k, L = d["words"], 0, []
    for p, page in enumerate(d["pages"]):
        for row in page.split("/"):
            row = row.strip(); ws = row.strip("*").split(); assert [q[0] for q in w[k:k + len(ws)]] == ws, f"page {p + 1}: {ws} are not the voice's words"
            L.append([p, int(row.startswith("*")), [[a, round(PRE + b, 3)] for a, b in w[k:k + len(ws)]]]); k += len(ws)
    assert k == len(w), "the pages end before the voice does"
    o = {q: v for q, v in d.items() if q not in ("pages", "words", "env")}; return {"side": "left", "x": 140, "maxw": 760, "veil": .8, **o, "lines": L, "env": loudness(wav) if wav else d.get("env", ""), "e0": int(PRE * PER)}


if __name__ == "__main__": json.dump(plan(json.load(open(sys.argv[1])), *sys.argv[3:4]), open(sys.argv[2], "w"), ensure_ascii=False)

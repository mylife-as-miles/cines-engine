"""The D-Word intro theme on Gemini Lyria 3.5 (the author, 1 December 2026: "Generate new song with gemini lyria"; the
lyrics approved by the author: "Go with these lyrics").

POST https://generativelanguage.googleapis.com/v1beta/interactions {"model": "lyria-3.5", "input": prompt}; the
environment's network secret adds the key header. The audio is the base64 `audio` content of the `model_output` step;
any text the model returns (its lyrics and structure) is kept beside it. One request; a block is reported, not retried.

Usage: lyria_theme.py OUT_BASENAME   (writes OUT_BASENAME.mp3 and OUT_BASENAME.json)
"""
import base64
import json
import sys
import urllib.error
import urllib.request

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
PROMPT = """A 30-second theme song for an adult animated sitcom set in a corporate office in Hell. Upbeat big-band \
swing at about 120 BPM: brass section hits, swing drums, walking upright bass, piano stabs. A cheeky, confident male \
lead vocal with clear diction, every word intelligible, and a group of voices shouting the title. Sung exactly as \
written, in this order and at these times:
[0:00-0:03] Ron's on the phone,
[0:03-0:05] Chaz is laughing on his own,
[0:05-0:09] Stan's the boss with a heart of stone,
[0:09-0:11] Karen's on the case,
[0:11-0:12] Gary pulls a face,
[0:12-0:15] Piper strikes a pose,
[0:15-0:20] Nine to five forever, that's how eternity goes!
[0:20-0:22] (group shout) The D-Word!
[0:22-0:30] Instrumental brass button, building, ending on one big final brass hit at 0:29 with a short ring-out.
Total length 30 seconds. In tune at A = 440."""


def main():
    out = sys.argv[1]
    body = {"model": "lyria-3.5", "input": PROMPT}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            resp = json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace")[:600])
        sys.exit(1)
    audio, mime, text = None, None, []
    for st in resp.get("steps", []):
        if st.get("type") != "model_output":
            continue
        for c in st.get("content", []):
            if c.get("type") == "audio" and audio is None:
                audio, mime = base64.b64decode(c["data"]), c.get("mime_type", "audio/mpeg")
            elif c.get("type") == "text":
                text.append(c.get("text", ""))
    if not audio:
        print("no audio returned:", ("\n".join(text) or json.dumps(resp))[:600])
        sys.exit(1)
    ext = ".wav" if "wav" in (mime or "") else ".mp3"
    open(out + ext, "wb").write(audio)
    json.dump({"model": "lyria-3.5", "prompt": PROMPT, "mime_type": mime, "model_text": "\n".join(text)},
              open(out + ".json", "w"), indent=1)
    print("wrote", out + ext, len(audio) // 1024, "KB", mime)
    print("model text:", "\n".join(text)[:1500])


if __name__ == "__main__":
    main()
